import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/services.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:vibration/vibration.dart';

/// TTS + vibração com debounce para orientação em tempo real na captura.
class AudioGuidanceService {
  AudioGuidanceService({
    Duration speakDebounce = const Duration(milliseconds: 500),
  }) : _speakDebounce = speakDebounce;

  final Duration _speakDebounce;
  final FlutterTts _tts = FlutterTts();

  bool _ready = false;
  String? _lastSpoken;
  DateTime? _lastSpokenAt;
  bool _isSpeaking = false;

  Future<void> init() async {
    if (kIsWeb || _ready) return;
    await _tts.setLanguage('pt-BR');
    await _tts.setSpeechRate(0.48);
    await _tts.setVolume(1.0);
    await _tts.setPitch(1.0);
    _tts.setCompletionHandler(() {
      _isSpeaking = false;
    });
    _ready = true;
  }

  /// Fala [message] se não for repetição recente (debounce).
  Future<void> guide(String message, {bool force = false}) async {
    if (kIsWeb || message.trim().isEmpty) return;
    await init();

    final now = DateTime.now();
    if (!force) {
      if (_isSpeaking) return;
      if (_lastSpoken == message &&
          _lastSpokenAt != null &&
          now.difference(_lastSpokenAt!) < _speakDebounce) {
        return;
      }
      // Evita enfileirar orientações diferentes a cada frame.
      if (_lastSpokenAt != null &&
          now.difference(_lastSpokenAt!) < _speakDebounce) {
        return;
      }
    }

    _lastSpoken = message;
    _lastSpokenAt = now;
    _isSpeaking = true;
    try {
      await _tts.stop();
      await _tts.speak(message);
    } catch (_) {
      _isSpeaking = false;
    }
  }

  Future<void> speakNow(String message) async {
    await guide(message, force: true);
  }

  Future<void> stop() async {
    if (kIsWeb) return;
    _isSpeaking = false;
    try {
      await _tts.stop();
    } catch (_) {}
  }

  Future<void> lightTap() async {
    HapticFeedback.lightImpact();
  }

  /// Vibração dupla rápida (confirmação positiva de enquadramento).
  Future<void> doublePulse() async {
    HapticFeedback.mediumImpact();
    try {
      final hasVibrator = await Vibration.hasVibrator();
      if (hasVibrator == true) {
        await Vibration.vibrate(pattern: [0, 80, 60, 80]);
        return;
      }
    } catch (_) {
      // Fallback abaixo.
    }
    await Future<void>.delayed(const Duration(milliseconds: 100));
    HapticFeedback.mediumImpact();
  }

  Future<void> dispose() async {
    await stop();
  }
}
