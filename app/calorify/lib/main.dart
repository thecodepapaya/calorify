import 'package:calorify/app.dart';
import 'package:calorify/core/config/env_config.dart';
import 'package:calorify/core/db/mock_data/data_source_config.dart';
import 'package:calorify/core/services/database_service.dart';
import 'package:calorify/firebase_options.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:i18n/i18n.dart';
import 'package:measure_flutter/measure_flutter.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Initialize with device locale immediately (no DB access yet)
  LocaleSettings.useDeviceLocaleSync();

  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);

  EnvConfig.instance.init();
  DataSourceConfig.configureForEnvironment(flavor: EnvConfig.instance.flavor);
  DatabaseService.initialize();

  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Colors.transparent,
      statusBarIconBrightness: Brightness.dark,
    ),
  );

  const measureApiKey = String.fromEnvironment('MEASURE_API_KEY');
  if (measureApiKey.isEmpty) {
    _runApp();
    return;
  }

  // API key and URL come from AndroidManifest; sampling is configured on
  // the Measure dashboard.
  await Measure.instance.init(_runApp, config: const MeasureConfig());
}

void _runApp() {
  runApp(TranslationProvider(child: const ProviderScope(child: CalorifyApp())));
}
