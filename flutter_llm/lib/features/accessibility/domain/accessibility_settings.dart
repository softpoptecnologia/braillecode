enum AppFontSize { small, medium, large, xlarge }

/// Configurações de acessibilidade (espelha o Photo-Text-Recognizer).
class AccessibilitySettings {
  const AccessibilitySettings({
    this.voiceEnabled = true,
    this.autoReadCode = false,
    this.readOnScanComplete = true,
    this.audioSpeed = 0.9,
    this.audioPitch = 1.0,
    this.fontSize = AppFontSize.medium,
    this.highContrast = false,
    this.colorBlindMode = false,
    this.announcePageChanges = true,
    this.hapticFeedback = false,
    this.soundFeedback = true,
  });

  final bool voiceEnabled;
  final bool autoReadCode;
  final bool readOnScanComplete;
  final double audioSpeed; // 0.5–2.0
  final double audioPitch; // 0.5–2.0
  final AppFontSize fontSize;
  final bool highContrast;
  final bool colorBlindMode;
  final bool announcePageChanges;
  final bool hapticFeedback;
  final bool soundFeedback;

  static const defaults = AccessibilitySettings();

  double get textScale {
    switch (fontSize) {
      case AppFontSize.small:
        return 0.9;
      case AppFontSize.medium:
        return 1.0;
      case AppFontSize.large:
        return 1.15;
      case AppFontSize.xlarge:
        return 1.3;
    }
  }

  /// Converte velocidade web (0.5–2) para flutter_tts (≈0.2–1.0).
  double get ttsSpeechRate => (audioSpeed * 0.5).clamp(0.2, 1.0);

  AccessibilitySettings copyWith({
    bool? voiceEnabled,
    bool? autoReadCode,
    bool? readOnScanComplete,
    double? audioSpeed,
    double? audioPitch,
    AppFontSize? fontSize,
    bool? highContrast,
    bool? colorBlindMode,
    bool? announcePageChanges,
    bool? hapticFeedback,
    bool? soundFeedback,
  }) {
    return AccessibilitySettings(
      voiceEnabled: voiceEnabled ?? this.voiceEnabled,
      autoReadCode: autoReadCode ?? this.autoReadCode,
      readOnScanComplete: readOnScanComplete ?? this.readOnScanComplete,
      audioSpeed: audioSpeed ?? this.audioSpeed,
      audioPitch: audioPitch ?? this.audioPitch,
      fontSize: fontSize ?? this.fontSize,
      highContrast: highContrast ?? this.highContrast,
      colorBlindMode: colorBlindMode ?? this.colorBlindMode,
      announcePageChanges: announcePageChanges ?? this.announcePageChanges,
      hapticFeedback: hapticFeedback ?? this.hapticFeedback,
      soundFeedback: soundFeedback ?? this.soundFeedback,
    );
  }

  Map<String, Object> toJson() => {
        'voiceEnabled': voiceEnabled,
        'autoReadCode': autoReadCode,
        'readOnScanComplete': readOnScanComplete,
        'audioSpeed': audioSpeed,
        'audioPitch': audioPitch,
        'fontSize': fontSize.name,
        'highContrast': highContrast,
        'colorBlindMode': colorBlindMode,
        'announcePageChanges': announcePageChanges,
        'hapticFeedback': hapticFeedback,
        'soundFeedback': soundFeedback,
      };

  factory AccessibilitySettings.fromJson(Map<String, dynamic> json) {
    return AccessibilitySettings(
      voiceEnabled: json['voiceEnabled'] as bool? ?? true,
      autoReadCode: json['autoReadCode'] as bool? ?? false,
      readOnScanComplete: json['readOnScanComplete'] as bool? ?? true,
      audioSpeed: (json['audioSpeed'] as num?)?.toDouble() ?? 0.9,
      audioPitch: (json['audioPitch'] as num?)?.toDouble() ?? 1.0,
      fontSize: AppFontSize.values.firstWhere(
        (e) => e.name == json['fontSize'],
        orElse: () => AppFontSize.medium,
      ),
      highContrast: json['highContrast'] as bool? ?? false,
      colorBlindMode: json['colorBlindMode'] as bool? ?? false,
      announcePageChanges: json['announcePageChanges'] as bool? ?? true,
      hapticFeedback: json['hapticFeedback'] as bool? ?? false,
      soundFeedback: json['soundFeedback'] as bool? ?? true,
    );
  }
}
