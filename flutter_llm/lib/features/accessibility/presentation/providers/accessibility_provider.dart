import 'dart:convert';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:brillecode/features/accessibility/domain/accessibility_settings.dart';
import 'package:brillecode/features/scanner/data/services/narration_service.dart';

const _prefsKey = 'accessibility-settings';

final narrationServiceProvider = Provider<NarrationService>((ref) {
  final service = NarrationService();
  ref.onDispose(service.dispose);
  return service;
});

final accessibilityProvider =
    StateNotifierProvider<AccessibilityNotifier, AccessibilitySettings>((ref) {
  return AccessibilityNotifier(ref.watch(narrationServiceProvider));
});

class AccessibilityNotifier extends StateNotifier<AccessibilitySettings> {
  AccessibilityNotifier(this._narration) : super(AccessibilitySettings.defaults) {
    _load();
  }

  final NarrationService _narration;

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_prefsKey);
    if (raw == null) return;
    try {
      final map = jsonDecode(raw) as Map<String, dynamic>;
      state = AccessibilitySettings.fromJson(map);
      await _narration.applySettings(state);
    } catch (_) {
      // mantém defaults
    }
  }

  Future<void> _persist() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_prefsKey, jsonEncode(state.toJson()));
    await _narration.applySettings(state);
  }

  Future<void> update(AccessibilitySettings Function(AccessibilitySettings) fn) async {
    state = fn(state);
    await _persist();
    if (state.hapticFeedback) {
      HapticFeedback.selectionClick();
    }
    if (state.soundFeedback) {
      SystemSound.play(SystemSoundType.click);
    }
  }

  Future<void> setVoiceEnabled(bool v) =>
      update((s) => s.copyWith(voiceEnabled: v));
  Future<void> setAutoReadCode(bool v) =>
      update((s) => s.copyWith(autoReadCode: v));
  Future<void> setReadOnScanComplete(bool v) =>
      update((s) => s.copyWith(readOnScanComplete: v));
  Future<void> setAudioSpeed(double v) =>
      update((s) => s.copyWith(audioSpeed: v.clamp(0.5, 2.0)));
  Future<void> setAudioPitch(double v) =>
      update((s) => s.copyWith(audioPitch: v.clamp(0.5, 2.0)));
  Future<void> setFontSize(AppFontSize v) =>
      update((s) => s.copyWith(fontSize: v));
  Future<void> setHighContrast(bool v) =>
      update((s) => s.copyWith(highContrast: v));
  Future<void> setColorBlindMode(bool v) =>
      update((s) => s.copyWith(colorBlindMode: v));
  Future<void> setAnnouncePageChanges(bool v) =>
      update((s) => s.copyWith(announcePageChanges: v));
  Future<void> setHapticFeedback(bool v) =>
      update((s) => s.copyWith(hapticFeedback: v));
  Future<void> setSoundFeedback(bool v) =>
      update((s) => s.copyWith(soundFeedback: v));

  Future<void> reset() async {
    state = AccessibilitySettings.defaults;
    await _persist();
    if (state.voiceEnabled) {
      await _narration.speak('Configurações resetadas para o padrão');
    }
  }

  Future<void> announcePage(String message) async {
    if (!state.voiceEnabled || !state.announcePageChanges) return;
    await _narration.speak(message);
  }

  Future<void> lightFeedback() async {
    if (state.hapticFeedback) HapticFeedback.lightImpact();
    if (state.soundFeedback) SystemSound.play(SystemSoundType.click);
  }
}
