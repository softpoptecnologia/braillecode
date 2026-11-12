import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter_tts/flutter_tts.dart';
import 'package:brillecode/features/accessibility/domain/accessibility_settings.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';

/// Narra em português o resultado (respeita configurações de acessibilidade).
class NarrationService {
  FlutterTts? _tts;
  bool _ready = false;
  AccessibilitySettings _settings = AccessibilitySettings.defaults;

  FlutterTts get _engine => _tts ??= FlutterTts();

  Future<void> applySettings(AccessibilitySettings settings) async {
    _settings = settings;
    if (kIsWeb || !_ready) return;
    await _engine.setSpeechRate(settings.ttsSpeechRate);
    await _engine.setPitch(settings.audioPitch.clamp(0.5, 2.0));
  }

  Future<void> init() async {
    if (kIsWeb) return;
    if (_ready) return;
    await _engine.setLanguage('pt-BR');
    await _engine.setSpeechRate(_settings.ttsSpeechRate);
    await _engine.setVolume(1.0);
    await _engine.setPitch(_settings.audioPitch.clamp(0.5, 2.0));
    _ready = true;
  }

  Future<void> stop() async {
    if (kIsWeb || _tts == null) return;
    await _tts!.stop();
  }

  Future<void> speak(String text) async {
    if (kIsWeb || text.trim().isEmpty) return;
    if (!_settings.voiceEnabled) return;
    await init();
    await _engine.setSpeechRate(_settings.ttsSpeechRate);
    await _engine.setPitch(_settings.audioPitch.clamp(0.5, 2.0));
    await _engine.stop();
    await _engine.speak(text);
  }

  String buildScript({
    required List<Block> blocks,
    String? pythonCode,
    bool includeCode = true,
  }) {
    if (blocks.isEmpty) {
      return 'Nenhum bloco foi reconhecido. Tente outra foto com o texto mais legível.';
    }

    final buffer = StringBuffer();
    buffer.write('Resultado da I A. ');
    buffer.write(
      blocks.length == 1
          ? 'Foi detectado 1 bloco. '
          : 'Foram detectados ${blocks.length} blocos. ',
    );

    for (var i = 0; i < blocks.length; i++) {
      buffer.write('Bloco ${i + 1}: ${_describeBlock(blocks[i])}. ');
    }

    if (includeCode && pythonCode != null && pythonCode.trim().isNotEmpty) {
      final cleaned = pythonCode
          .split('\n')
          .where((l) => !l.trim().startsWith('#'))
          .join(' ')
          .trim();
      buffer.write('Código Python: ${_speakable(cleaned)}.');
    }

    return buffer.toString().trim();
  }

  Future<void> narrateResult({
    required List<Block> blocks,
    String? pythonCode,
    bool force = false,
  }) async {
    if (!_settings.voiceEnabled) return;
    if (!force && !_settings.readOnScanComplete && !_settings.autoReadCode) {
      // Ainda narra o resumo se readOnScanComplete; se só autoReadCode, narra código
      return;
    }

    final includeCode = force || _settings.autoReadCode || _settings.readOnScanComplete;
    final includeBlocks = force || _settings.readOnScanComplete;

    if (!includeBlocks && includeCode && pythonCode != null) {
      await speak('Código Python: ${_speakable(pythonCode)}');
      return;
    }

    await speak(
      buildScript(
        blocks: blocks,
        pythonCode: includeCode ? pythonCode : null,
        includeCode: includeCode,
      ),
    );
  }

  /// Sempre narra (botão 🔊), se a voz estiver ligada.
  Future<void> narrateNow({
    required List<Block> blocks,
    String? pythonCode,
  }) async {
    await speak(buildScript(blocks: blocks, pythonCode: pythonCode));
  }

  String _describeBlock(Block block) {
    final expr = _speakable(block.identifiedExpression);
    switch (block.type) {
      case BlockType.assignment:
        return 'Atribuição: $expr';
      case BlockType.conditional:
        return 'Condição se';
      case BlockType.condition:
        return 'Comparação: $expr';
      case BlockType.output:
        return 'Ação: $expr';
      case BlockType.elseBlock:
        return 'Senão';
      case BlockType.start:
        return 'Início';
      case BlockType.end:
        return 'Fim';
    }
  }

  String _speakable(String expression) {
    return expression
        .replaceAll('<=', ' menor ou igual a ')
        .replaceAll('>=', ' maior ou igual a ')
        .replaceAll('==', ' igual a ')
        .replaceAll('!=', ' diferente de ')
        .replaceAll('=', ' igual a ')
        .replaceAll('>', ' maior que ')
        .replaceAll('<', ' menor que ')
        .replaceAll('+', ' mais ')
        .replaceAll('-', ' menos ')
        .replaceAll('*', ' vezes ')
        .replaceAll('/', ' dividido por ')
        .replaceAll('print(', 'imprimir ')
        .replaceAll(')', '')
        .replaceAll(RegExp(r'\bif\b', caseSensitive: false), 'se')
        .replaceAll(RegExp(r'\belse\b', caseSensitive: false), 'senão')
        .replaceAll(RegExp(r'\s+'), ' ')
        .trim();
  }

  void dispose() {
    _tts?.stop();
    _tts = null;
    _ready = false;
  }
}
