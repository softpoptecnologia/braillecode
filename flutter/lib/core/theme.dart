import 'package:flutter/material.dart';

/// Tema inspirado no Photo-Text-Recognizer (fundo escuro + verde esmeralda).
class BrilleTheme {
  static const Color background = Color(0xFF09090B); // zinc-950
  static const Color surface = Color(0xFF18181B); // zinc-900
  static const Color surfaceAlt = Color(0xFF27272A); // zinc-800
  static const Color primary = Color(0xFF10B981); // emerald-500
  static const Color primaryDark = Color(0xFF059669); // emerald-600
  static const Color primaryMuted = Color(0xFF6EE7B7); // emerald-300
  static const Color text = Color(0xFFFAFAFA);
  static const Color textMuted = Color(0xFFA1A1AA); // zinc-400
  static const Color border = Color(0xFF3F3F46); // zinc-700
  static const Color codeGreen = Color(0xFF6EE7B7);

  static ThemeData dark() {
    final base = ColorScheme.fromSeed(
      seedColor: primary,
      brightness: Brightness.dark,
    );
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      scaffoldBackgroundColor: background,
      colorScheme: base.copyWith(
        primary: primary,
        surface: surface,
        onPrimary: Colors.black,
        onSurface: text,
      ),
      appBarTheme: const AppBarTheme(
        backgroundColor: Color(0xFF064E3B),
        foregroundColor: text,
        elevation: 0,
        centerTitle: false,
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: primary,
          foregroundColor: Colors.black,
          minimumSize: const Size.fromHeight(56),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
          textStyle: const TextStyle(
            fontSize: 17,
            fontWeight: FontWeight.w600,
          ),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: text,
          side: const BorderSide(color: border, width: 2),
          minimumSize: const Size.fromHeight(56),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
          backgroundColor: surfaceAlt,
          textStyle: const TextStyle(
            fontSize: 17,
            fontWeight: FontWeight.w600,
          ),
        ),
      ),
      cardTheme: CardThemeData(
        color: surface,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: const BorderSide(color: border),
        ),
      ),
      tabBarTheme: const TabBarThemeData(
        labelColor: primaryMuted,
        unselectedLabelColor: textMuted,
        indicatorColor: primary,
      ),
    );
  }
}
