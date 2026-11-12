import 'dart:typed_data';

import 'package:google_generative_ai/google_generative_ai.dart';
import 'package:image/image.dart' as img;
import 'package:brillecode/core/api_config.dart';

const _geminiPrompt =
    'Analise a imagem com blocos físicos de programação (texto/Braille). '
    'Identifique variáveis, print, if/else e respeite a indentação visual. '
    'Retorne APENAS o código Python executável, sem markdown.';

/// Prioridade: `--dart-define=GEMINI_API_KEY=...` → senão [ApiConfig.geminiApiKey].
String get geminiApiKey {
  const fromEnv = String.fromEnvironment('GEMINI_API_KEY');
  if (fromEnv.isNotEmpty) return fromEnv;
  final fromCode = ApiConfig.geminiApiKey.trim();
  if (fromCode.isNotEmpty && fromCode != 'COLE_SUA_CHAVE_AQUI') {
    return fromCode;
  }
  return '';
}

List<String> get _modelsToTry {
  final seen = <String>{};
  final list = <String>[];
  for (final name in [
    ApiConfig.geminiModel,
    ...ApiConfig.geminiFallbackModels,
  ]) {
    final trimmed = name.trim();
    if (trimmed.isEmpty || !seen.add(trimmed)) continue;
    list.add(trimmed);
  }
  return list.take(3).toList();
}

bool _isTransientOverload(Object error) {
  final text = error.toString().toUpperCase();
  return text.contains('503') ||
      text.contains('UNAVAILABLE') ||
      text.contains('HIGH DEMAND') ||
      text.contains('RESOURCE_EXHAUSTED') ||
      text.contains('429') ||
      text.contains('TIMEOUT');
}

Uint8List _compressForApi(Uint8List bytes) {
  try {
    final decoded = img.decodeImage(bytes);
    if (decoded == null) return bytes;

    final resized = decoded.width > 1280
        ? img.copyResize(decoded, width: 1280)
        : decoded;

    return Uint8List.fromList(
      img.encodeJpg(resized, quality: 70),
    );
  } catch (_) {
    return bytes;
  }
}

/// Status amigáveis para a tela (sem nomes técnicos de modelo).
enum GeminiUserStatus {
  preparing,
  reading,
  busyRetrying,
  almostDone,
}

/// Envia a foto dos blocos ao Gemini e devolve só o código Python.
Future<String> processImageWithGemini(
  Uint8List imageBytes, {
  void Function(GeminiUserStatus status)? onStatus,
}) async {
  final apiKey = geminiApiKey;
  if (apiKey.isEmpty) {
    throw StateError(
      'A chave da inteligência artificial ainda não foi configurada. '
      'Peça ajuda a um responsável para concluir a configuração.',
    );
  }
  if (imageBytes.isEmpty) {
    throw ArgumentError('A foto está vazia. Tire outra foto dos blocos.');
  }

  onStatus?.call(GeminiUserStatus.preparing);
  final payload = _compressForApi(imageBytes);

  final models = _modelsToTry;
  Object? lastError;

  for (var i = 0; i < models.length; i++) {
    final modelName = models[i];
    onStatus?.call(
      i == 0 ? GeminiUserStatus.reading : GeminiUserStatus.busyRetrying,
    );

    try {
      final model = GenerativeModel(
        model: modelName,
        apiKey: apiKey,
      );

      final response = await model
          .generateContent([
            Content.multi([
              TextPart(_geminiPrompt),
              DataPart('image/jpeg', payload),
            ]),
          ])
          .timeout(const Duration(seconds: 25));

      final text = response.text?.trim();
      if (text == null || text.isEmpty) {
        throw StateError(
          'Não consegui entender os blocos nesta foto. '
          'Tente de novo com melhor iluminação e enquadramento.',
        );
      }
      onStatus?.call(GeminiUserStatus.almostDone);
      return _stripMarkdownFence(text);
    } catch (e) {
      lastError = e;
      final hasNext = i < models.length - 1;
      if (hasNext) {
        onStatus?.call(GeminiUserStatus.busyRetrying);
        if (_isTransientOverload(e)) {
          await Future<void>.delayed(const Duration(milliseconds: 400));
        }
        continue;
      }
    }
  }

  if (lastError != null && _isTransientOverload(lastError)) {
    throw StateError(
      'O serviço está temporariamente ocupado. '
      'Aguarde alguns segundos e toque em tentar novamente.',
    );
  }

  throw StateError(
    'Não foi possível interpretar os blocos agora. '
    'Toque em tentar novamente ou tire uma nova foto.',
  );
}

String _stripMarkdownFence(String raw) {
  var text = raw.trim();
  if (text.startsWith('```')) {
    final lines = text.split('\n');
    if (lines.isNotEmpty) lines.removeAt(0);
    if (lines.isNotEmpty && lines.last.trim() == '```') {
      lines.removeLast();
    }
    text = lines.join('\n').trim();
  }
  return text;
}
