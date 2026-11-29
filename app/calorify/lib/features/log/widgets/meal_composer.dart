import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:calorify/core/constants/analytics_events.dart';
import 'package:calorify/core/constants/styles.dart';
import 'package:calorify/core/providers/home_providers.dart';
import 'package:calorify/core/services/analytics.dart';
import 'package:calorify/core/services/picker_service.dart';
import 'package:calorify/features/home/utils/local_text_meal_analysis_flow.dart';
import 'package:calorify/features/home/utils/meal_analysis_flow.dart';
import 'package:calorify/features/home/widgets/bottom_sheet/disclaimer_sheet.dart'
    show getSnapDisclaimer;
import 'package:calorify/features/home/widgets/disclaimer_button.dart';
import 'package:calorify/shared_widgets/app_button.dart';
import 'package:calorify/shared_widgets/meal_analysis_tip_line.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:i18n/i18n.dart';
import 'package:material_ui/material_ui.dart';
import 'package:services/services.dart';
import 'package:widgets/widgets.dart';

/// Single input card for logging a meal: describe it in text, or attach a
/// photo from the camera or gallery. Both paths open the staged analysis flow.
class MealComposer extends StatefulWidget {
  const MealComposer({super.key});

  @override
  State<MealComposer> createState() => _MealComposerState();
}

class _MealComposerState extends State<MealComposer> {
  final _textController = TextEditingController();
  bool _isAnalyzingText = false;
  bool _isUploadingImage = false;
  File? _imageFile;

  bool get _isBusy => _isAnalyzingText || _imageFile != null;

  @override
  void initState() {
    super.initState();
    // Rebuild so Analyze enables as soon as there is text.
    _textController.addListener(() => setState(() {}));
  }

  @override
  void dispose() {
    _textController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;
    final textTheme = theme.textTheme;

    return Padding(
      padding: globalMargin,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: globalInnerPadding,
            decoration: BoxDecoration(
              borderRadius: globalRadius,
              border: Border.all(
                color: colorScheme.primary.withValues(alpha: 0.3),
                width: 2,
              ),
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  colorScheme.primary.withValues(alpha: 0.08),
                  colorScheme.primary.withValues(alpha: 0.03),
                ],
              ),
            ),
            child:
                _imageFile != null
                    ? _buildImagePreview(colorScheme, textTheme)
                    : Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        _buildHeader(colorScheme, textTheme),
                        const SizedBox(height: 10),
                        _buildTextField(colorScheme, textTheme),
                        const SizedBox(height: 12),
                        _buildToolbar(colorScheme, textTheme),
                      ],
                    ),
          ),
          const SizedBox(height: 10),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4),
            child: MealAnalysisTipLine(
              loadRemote: false,
              textAlign: TextAlign.start,
              textStyle: textTheme.bodySmall?.copyWith(
                color: colorScheme.onSurfaceVariant,
                height: 1.35,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildHeader(ColorScheme colorScheme, TextTheme textTheme) {
    return Row(
      children: [
        Icon(AppIcons.wandSparkles, size: 20, color: colorScheme.primary),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            t.home.mealDescription.title,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.w600,
              color: colorScheme.onSurface,
            ),
          ),
        ),
        DisclaimerButton(data: getSnapDisclaimer()),
      ],
    );
  }

  Widget _buildTextField(ColorScheme colorScheme, TextTheme textTheme) {
    return TextFormField(
      controller: _textController,
      enabled: !_isBusy,
      maxLength: 2000,
      minLines: 3,
      maxLines: 5,
      textCapitalization: TextCapitalization.sentences,
      decoration: InputDecoration(
        counterText: '',
        filled: true,
        fillColor: colorScheme.surface,
        border: OutlineInputBorder(
          borderRadius: globalRadius,
          borderSide: BorderSide(color: colorScheme.outline),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: globalRadius,
          borderSide: BorderSide(color: colorScheme.outline),
        ),
        hintText: t.home.mealDescription.hint,
        hintStyle: textTheme.bodyLarge?.copyWith(
          color: colorScheme.onSurface.withValues(alpha: 0.6),
        ),
      ),
    );
  }

  Widget _buildToolbar(ColorScheme colorScheme, TextTheme textTheme) {
    final hasText = _textController.text.trim().isNotEmpty;

    return LayoutBuilder(
      builder: (context, constraints) {
        // On narrow phones the camera label would push Analyze off the row.
        final compact = constraints.maxWidth < 300;
        return Row(
          children: [
            if (compact)
              _buildIconAction(
                colorScheme: colorScheme,
                icon: AppIcons.camera,
                tooltip: t.home.mealSnap.openCamera,
                onPressed:
                    () => _pickImage(
                      fromCamera: true,
                      event: AnalyticsEvent.mealSnapFromCamera,
                    ),
              )
            else
              Flexible(
                flex: 3,
                child: OutlinedButton(
                  onPressed:
                      _isBusy
                          ? null
                          : () => _pickImage(
                            fromCamera: true,
                            event: AnalyticsEvent.mealSnapFromCamera,
                          ),
                  style: OutlinedButton.styleFrom(
                    minimumSize: const Size(0, appButtonCompactMinHeight),
                    padding: appButtonCompactPadding,
                    side: BorderSide(color: colorScheme.outline),
                    backgroundColor: colorScheme.surface,
                    shape: RoundedSuperellipseBorder(
                      borderRadius: buttonRadius,
                    ),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(
                        AppIcons.camera,
                        size: 18,
                        color: colorScheme.primary,
                      ),
                      const SizedBox(width: 6),
                      Flexible(
                        child: Text(
                          t.home.mealSnap.openCamera,
                          overflow: TextOverflow.ellipsis,
                          style: textTheme.bodyMedium?.copyWith(
                            color: colorScheme.onSurface,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            const SizedBox(width: 8),
            _buildIconAction(
              colorScheme: colorScheme,
              icon: AppIcons.imagePlus,
              tooltip: t.home.mealSnap.gallery,
              onPressed:
                  () => _pickImage(
                    fromCamera: false,
                    event: AnalyticsEvent.mealSnapFromGallery,
                  ),
            ),
            const SizedBox(width: 8),
            // Takes the rest of the row and keeps Analyze right-aligned;
            // scales down only when a long label cannot fit.
            Expanded(
              flex: 4,
              child: FittedBox(
                fit: BoxFit.scaleDown,
                alignment: Alignment.centerRight,
                child: AppButton(
                  variant: AppButtonVariant.primary,
                  analyticsEvent: AnalyticsEvent.addMealFromDescription,
                  onPressed: hasText && !_isBusy ? _analyzeText : null,
                  isLoading: _isAnalyzingText,
                  text: t.home.mealDescription.analyzeMeal,
                  leadingIcon: AppIcons.wandSparkles,
                  minimumSize: const Size(0, appButtonCompactMinHeight),
                  padding: appButtonCompactPadding,
                ),
              ),
            ),
          ],
        );
      },
    );
  }

  Widget _buildIconAction({
    required ColorScheme colorScheme,
    required IconData icon,
    required String tooltip,
    required VoidCallback onPressed,
  }) {
    return IconButton.outlined(
      tooltip: tooltip,
      onPressed: _isBusy ? null : onPressed,
      style: IconButton.styleFrom(
        minimumSize: const Size.square(appButtonCompactMinHeight),
        side: BorderSide(color: colorScheme.outline),
        backgroundColor: colorScheme.surface,
        shape: RoundedSuperellipseBorder(borderRadius: buttonRadius),
      ),
      icon: Icon(icon, size: 18, color: colorScheme.primary),
    );
  }

  Widget _buildImagePreview(ColorScheme colorScheme, TextTheme textTheme) {
    final status =
        _isUploadingImage
            ? t.home.mealSnap.uploadingPhoto
            : t.home.mealSnap.compressingPhoto;
    return Container(
      width: double.infinity,
      height: 160,
      decoration: BoxDecoration(
        borderRadius: globalRadius,
        image: DecorationImage(
          image: FileImage(_imageFile!),
          fit: BoxFit.cover,
        ),
      ),
      foregroundDecoration: BoxDecoration(
        color: colorScheme.shadow.withValues(alpha: 0.5),
        borderRadius: globalRadius,
      ),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          AppLoader(color: colorScheme.surface),
          const SizedBox(height: 8),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Text(
              status,
              textAlign: TextAlign.center,
              style: textTheme.bodyMedium?.copyWith(
                color: colorScheme.surface,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Future<void> _pickImage({
    required bool fromCamera,
    required AnalyticsEvent event,
  }) async {
    Analytics.instance.logEvent(event);
    final picker = ImagePickerService();
    final image =
        fromCamera
            ? await picker.pickImageFromCamera()
            : await picker.pickImageFromGallery();
    if (image == null) return;
    await _analyzeImage(image);
  }

  Future<void> _analyzeImage(File image) async {
    final container = ProviderScope.containerOf(context, listen: false);
    setState(() {
      _imageFile = image;
      _isUploadingImage = false;
    });

    Uint8List compressedImageBytes;
    try {
      compressedImageBytes = await ImageCompressionService.instance
          .compressMealImage(image);
      if (!mounted) return;
    } on MealImageTooLargeException {
      if (!mounted) return;
      showFlushbar(t.meal.imageTooLarge, context: context);
      _resetImage();
      return;
    } on Exception catch (e) {
      if (!mounted) return;
      showFlushbar(t.meal.errorCompressingImage(error: e), context: context);
      _resetImage();
      return;
    }

    try {
      final repository = container.read(foodRepositoryProvider);
      final base64Image = base64Encode(compressedImageBytes);
      await showMealAnalysisV3Flow(
        context: context,
        start:
            (analysisId, requestContext, cancellation) =>
                repository.analyzeImageV3(
                  analysisId: analysisId,
                  imageBase64: base64Image,
                  context: requestContext,
                  cancellation: cancellation,
                ),
        imageBytes: compressedImageBytes,
      );
    } on MealImageTooLargeException {
      Analytics.instance.logEvent(AnalyticsEvent.mealDetectionFailure);
      if (!mounted) return;
      showFlushbar(t.meal.imageTooLarge, context: context);
    } on Exception catch (e) {
      Analytics.instance.logEvent(AnalyticsEvent.mealDetectionFailure);
      if (!mounted) return;
      showFlushbar(t.meal.failedToProcessImage(error: e), context: context);
    } finally {
      _resetImage();
    }
  }

  Future<void> _analyzeText() async {
    final description = _textController.text.trim();
    if (description.isEmpty) return;

    setState(() => _isAnalyzingText = true);

    var analysisCompleted = false;
    try {
      analysisCompleted = await showRoutedTextMealAnalysisFlow(
        context: context,
        textDescription: description,
      );
    } on Exception catch (e) {
      Analytics.instance.logEvent(AnalyticsEvent.mealDetectionFailure);
      if (mounted) {
        showFlushbar(t.meal.failedToProcess(error: e), context: context);
      }
    } finally {
      if (mounted) {
        setState(() {
          _isAnalyzingText = false;
          if (analysisCompleted) _textController.clear();
        });
      }
    }
  }

  void _resetImage() {
    if (!mounted) return;
    setState(() {
      _imageFile = null;
      _isUploadingImage = false;
    });
  }
}
