import 'dart:typed_data';
import 'dart:io';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';
import 'package:image/image.dart' as img;
import 'package:path_provider/path_provider.dart';
import 'package:path/path.dart' as path;
import 'package:brillecode/features/scanner/data/services/image_preprocessor.dart';
import 'package:brillecode/features/scanner/data/services/ocr_text_span.dart';

/// Serviço de OCR usando Google ML Kit (Android/iOS).
///
/// Agrupa palavras na mesma linha horizontal para o classificador
/// receber frases completas (`A = N`, `C > N`) em vez de tokens isolados.
class MLKitOCRService {
  MLKitOCRService({ImagePreprocessor? preprocessor})
      : _textRecognizer =
            kIsWeb ? null : TextRecognizer(script: TextRecognitionScript.latin),
        _preprocessor = preprocessor ?? ImagePreprocessor();

  final TextRecognizer? _textRecognizer;
  final ImagePreprocessor _preprocessor;
  bool _isDisposed = false;

  /// Reconhece texto e devolve uma entrada por linha de leitura.
  ///
  /// [tryFallbacks]: se true e a imagem vier vazia, tenta pré-processamentos.
  /// O [VisionService] pode desligar isso quando já testa variantes por fora.
  Future<List<OcrTextSpan>> recognizeText(
    Uint8List imageBytes, {
    bool tryFallbacks = true,
  }) async {
    if (_isDisposed) {
      throw StateError('MLKitOCRService já foi descartado');
    }

    if (kIsWeb) {
      print('>>> ML Kit OCR: ⚠️ Google ML Kit não é suportado no web');
      return [];
    }

    print('>>> ML Kit OCR: Iniciando reconhecimento...');
    print('>>> ML Kit OCR: Tamanho da imagem: ${imageBytes.length} bytes');

    var lines = await _recognizeLines(imageBytes);
    if (lines.isNotEmpty) {
      print('>>> ML Kit OCR: ✅ ${lines.length} linha(s)');
      return lines;
    }

    if (!tryFallbacks) {
      print('>>> ML Kit OCR: vazio (fallbacks desligados)');
      return [];
    }

    print('>>> ML Kit OCR: Sem texto — tentando pré-processamento...');
    final variants = <MapEntry<String, Uint8List>>[
      MapEntry(
        'advanced',
        _preprocessor.applyAdvancedPreprocessing(imageBytes),
      ),
      MapEntry(
        'handwriting',
        _preprocessor.applyHandwritingPreprocessing(imageBytes),
      ),
      MapEntry(
        'contrast',
        _preprocessor.adjustBrightnessAndContrast(imageBytes),
      ),
      MapEntry(
        'threshold',
        _preprocessor.applyThresholding(imageBytes),
      ),
    ];

    for (final variant in variants) {
      print('>>> ML Kit OCR: Tentativa "${variant.key}"...');
      lines = await _recognizeLines(variant.value);
      if (lines.isNotEmpty) {
        print(
          '>>> ML Kit OCR: ✅ ${lines.length} linha(s) com "${variant.key}"',
        );
        return lines;
      }
    }

    print('>>> ML Kit OCR: ❌ Nenhum texto reconhecido após fallbacks');
    return [];
  }

  Future<List<OcrTextSpan>> _recognizeLines(Uint8List imageBytes) async {
    final tempFile = await _saveTempImage(imageBytes);
    try {
      if (_textRecognizer == null) {
        throw StateError('TextRecognizer não inicializado (web não suportado)');
      }

      final inputImage = InputImage.fromFilePath(tempFile.path);
      final recognizedText = await _textRecognizer.processImage(inputImage);
      print('>>> ML Kit OCR: Texto completo: "${recognizedText.text}"');

      final wordSpans = <OcrTextSpan>[];
      for (final block in recognizedText.blocks) {
        for (final line in block.lines) {
          for (final element in line.elements) {
            final text = element.text.trim();
            if (text.isEmpty) continue;
            final box = element.boundingBox;
            wordSpans.add(
              OcrTextSpan(
                text: text,
                x: box.left.toDouble(),
                y: box.top.toDouble(),
                width: box.width.toDouble(),
                height: box.height.toDouble(),
              ),
            );
          }
        }
      }

      if (wordSpans.isEmpty) return [];

      final grouped = _groupWordsIntoLines(wordSpans);
      for (var i = 0; i < grouped.length; i++) {
        final span = grouped[i];
        print(
          '>>> OCR linha ${i + 1}: "${span.text}" @ (${span.x}, ${span.y})',
        );
      }
      return grouped;
    } finally {
      try {
        await tempFile.delete();
      } catch (_) {}
    }
  }

  /// Agrupa palavras próximas no eixo Y numa única linha (ordem de leitura).
  List<OcrTextSpan> _groupWordsIntoLines(List<OcrTextSpan> words) {
    if (words.isEmpty) return [];

    final sorted = List<OcrTextSpan>.from(words)
      ..sort((a, b) {
        final dy = a.y.compareTo(b.y);
        if (dy != 0) return dy;
        return a.x.compareTo(b.x);
      });

    final avgHeight =
        sorted.map((w) => w.height).reduce((a, b) => a + b) / sorted.length;
    final yThreshold = (avgHeight * 0.6).clamp(8.0, 80.0);

    final lines = <List<OcrTextSpan>>[];
    var current = <OcrTextSpan>[sorted.first];
    var currentY = sorted.first.y + sorted.first.height / 2;

    for (var i = 1; i < sorted.length; i++) {
      final word = sorted[i];
      final wordCenterY = word.y + word.height / 2;
      if ((wordCenterY - currentY).abs() <= yThreshold) {
        current.add(word);
        currentY = current.map((w) => w.y + w.height / 2).reduce((a, b) => a + b) /
            current.length;
      } else {
        lines.add(current);
        current = [word];
        currentY = wordCenterY;
      }
    }
    lines.add(current);

    return lines.map((lineWords) {
      lineWords.sort((a, b) => a.x.compareTo(b.x));
      final text = lineWords.map((w) => w.text).join(' ').trim();
      final minX = lineWords.map((w) => w.x).reduce((a, b) => a < b ? a : b);
      final minY = lineWords.map((w) => w.y).reduce((a, b) => a < b ? a : b);
      final maxRight = lineWords
          .map((w) => w.x + w.width)
          .reduce((a, b) => a > b ? a : b);
      final maxBottom = lineWords
          .map((w) => w.y + w.height)
          .reduce((a, b) => a > b ? a : b);
      return OcrTextSpan(
        text: text,
        x: minX,
        y: minY,
        width: maxRight - minX,
        height: maxBottom - minY,
      );
    }).where((span) => span.text.isNotEmpty).toList();
  }

  Future<List<String>> recognizeTextInROI(
    Uint8List imageBytes,
    int roiX,
    int roiY,
    int roiWidth,
    int roiHeight,
  ) async {
    try {
      final fullImage = img.decodeImage(imageBytes);
      if (fullImage == null) return [];

      final roi = img.copyCrop(
        fullImage,
        x: roiX,
        y: roiY,
        width: roiWidth,
        height: roiHeight,
      );
      final roiBytes = Uint8List.fromList(img.encodePng(roi));
      final lines = await recognizeText(roiBytes);
      return lines.map((e) => e.text).where((t) => t.isNotEmpty).toList();
    } catch (e) {
      print('>>> ERRO ao reconhecer texto na ROI: $e');
      return [];
    }
  }

  Future<List<String>> extractLetters(Uint8List imageBytes) async {
    try {
      final lines = await recognizeText(imageBytes);
      final letters = <String>[];
      final letterRegex = RegExp(r'^[A-Z0-9]$');

      for (final line in lines) {
        for (final token in line.text.split(RegExp(r'\s+'))) {
          final elementText = token.trim().toUpperCase();
          if (elementText.isEmpty) continue;
          if (letterRegex.hasMatch(elementText)) {
            letters.add(elementText);
          } else {
            for (final char in elementText.split('')) {
              if (letterRegex.hasMatch(char)) letters.add(char);
            }
          }
        }
      }

      return letters.toSet().toList();
    } catch (e) {
      print('>>> ERRO ao extrair letras: $e');
      return [];
    }
  }

  Future<List<String>> extractLettersFromROI(
    Uint8List imageBytes,
    int roiX,
    int roiY,
    int roiWidth,
    int roiHeight,
  ) async {
    try {
      final fullImage = img.decodeImage(imageBytes);
      if (fullImage == null) return [];

      final validX = roiX.clamp(0, fullImage.width - 1);
      final validY = roiY.clamp(0, fullImage.height - 1);
      final validWidth = (roiX + roiWidth).clamp(0, fullImage.width) - validX;
      final validHeight =
          (roiY + roiHeight).clamp(0, fullImage.height) - validY;
      if (validWidth <= 0 || validHeight <= 0) return [];

      final roi = img.copyCrop(
        fullImage,
        x: validX,
        y: validY,
        width: validWidth,
        height: validHeight,
      );
      return extractLetters(Uint8List.fromList(img.encodePng(roi)));
    } catch (e) {
      print('>>> ERRO ao extrair letras da ROI: $e');
      return [];
    }
  }

  /// Grava sempre PNG válido — bytes JPEG com extensão `.png` quebram o ML Kit.
  Future<File> _saveTempImage(Uint8List imageBytes) async {
    final tempDir = await getTemporaryDirectory();
    final timestamp = DateTime.now().millisecondsSinceEpoch;
    final tempFile = File(path.join(tempDir.path, 'mlkit_temp_$timestamp.png'));

    final decoded = img.decodeImage(imageBytes);
    if (decoded != null) {
      await tempFile.writeAsBytes(img.encodePng(decoded));
    } else {
      await tempFile.writeAsBytes(imageBytes);
    }

    if (!await tempFile.exists()) {
      throw Exception('Falha ao criar arquivo temporário');
    }
    return tempFile;
  }

  void dispose() {
    if (!_isDisposed) {
      _textRecognizer?.close();
      _isDisposed = true;
    }
  }
}
