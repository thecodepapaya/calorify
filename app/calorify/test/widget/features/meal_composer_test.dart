import 'package:calorify/features/log/widgets/meal_composer.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:i18n/i18n.dart';
import 'package:material_ui/material_ui.dart';

import '../../helpers/test_helpers.dart';
import '../../setup/all_tests.dart';

void main() {
  setUpAll(setupAllTests);

  Finder analyzeButton() => find.ancestor(
    of: find.text(t.home.mealDescription.analyzeMeal),
    matching: find.byType(ElevatedButton),
  );

  Future<void> pumpComposer(WidgetTester tester, double width) async {
    tester.view.physicalSize = Size(width, 700);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      wrapWithProviders(const SingleChildScrollView(child: MealComposer())),
    );
    await tester.pump();
  }

  testWidgets('shows a labelled camera action on a regular phone', (
    tester,
  ) async {
    await pumpComposer(tester, 390);

    expect(tester.takeException(), isNull);
    expect(find.text(t.home.mealSnap.openCamera), findsOneWidget);
    expect(find.byTooltip(t.home.mealSnap.gallery), findsOneWidget);
  });

  testWidgets('collapses the camera label on a narrow phone', (tester) async {
    await pumpComposer(tester, 320);

    expect(tester.takeException(), isNull);
    expect(find.text(t.home.mealSnap.openCamera), findsNothing);
    expect(find.byTooltip(t.home.mealSnap.openCamera), findsOneWidget);
  });

  testWidgets('enables Analyze only once there is text', (tester) async {
    await pumpComposer(tester, 390);

    expect(tester.widget<ElevatedButton>(analyzeButton()).onPressed, isNull);

    await tester.enterText(find.byType(TextField), 'Two eggs and toast');
    await tester.pump();

    expect(tester.widget<ElevatedButton>(analyzeButton()).onPressed, isNotNull);
  });
}
