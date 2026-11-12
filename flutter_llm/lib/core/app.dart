import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/theme.dart';
import 'package:brillecode/features/accessibility/presentation/providers/accessibility_provider.dart';
import 'package:brillecode/features/scanner/presentation/pages/home_page.dart';

class BrilleCodeApp extends ConsumerWidget {
  const BrilleCodeApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final settings = ref.watch(accessibilityProvider);

    var theme = BrilleTheme.dark();
    if (settings.highContrast) {
      theme = theme.copyWith(
        scaffoldBackgroundColor: Colors.black,
        cardTheme: theme.cardTheme.copyWith(
          color: const Color(0xFF111111),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
            side: const BorderSide(color: Colors.white, width: 2),
          ),
        ),
        colorScheme: theme.colorScheme.copyWith(
          primary: const Color(0xFF00FF66),
          onSurface: Colors.white,
        ),
      );
    }
    if (settings.colorBlindMode) {
      theme = theme.copyWith(
        colorScheme: theme.colorScheme.copyWith(
          primary: const Color(0xFF3B82F6),
        ),
      );
    }

    return MaterialApp(
      title: 'Braille Code',
      debugShowCheckedModeBanner: false,
      theme: theme,
      builder: (context, child) {
        return MediaQuery(
          data: MediaQuery.of(context).copyWith(
            textScaler: TextScaler.linear(settings.textScale),
          ),
          child: child ?? const SizedBox.shrink(),
        );
      },
      home: const HomePage(),
    );
  }
}
