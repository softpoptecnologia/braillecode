import 'dart:typed_data';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/data/services/mlkit_ocr_service.dart';
import 'package:brillecode/features/scanner/data/services/block_classifier.dart';
import 'package:brillecode/features/scanner/data/services/image_preprocessor.dart';
import 'package:brillecode/features/scanner/data/services/ocr_text_span.dart';

/// Resultado da visão: blocos + texto bruto do OCR (para debug na tela).
class VisionResult {
  const VisionResult({
    required this.blocks,
    required this.rawOcrLines,
  });

  final List<Block> blocks;
  final List<String> rawOcrLines;
}

/// Visão: OCR de texto → classificação (com variantes de imagem).
class VisionService {
  VisionService({
    MLKitOCRService? ocrService,
    BlockClassifier? blockClassifier,
    ImagePreprocessor? preprocessor,
  })  : _ocrService = ocrService ?? MLKitOCRService(),
        _blockClassifier = blockClassifier ?? BlockClassifier(),
        _preprocessor = preprocessor ?? ImagePreprocessor();

  final MLKitOCRService _ocrService;
  final BlockClassifier _blockClassifier;
  final ImagePreprocessor _preprocessor;

  /// Últimas linhas brutas do OCR (para mostrar na tela se falhar).
  List<String> lastRawOcrLines = const [];

  /// Mantido para o repositório atual (só blocos).
  Future<List<Block>> detectBlocks(Uint8List imageBytes) async {
    final result = await detectBlocksDetailed(imageBytes);
    lastRawOcrLines = result.rawOcrLines;
    return result.blocks;
  }

  Future<VisionResult> detectBlocksDetailed(Uint8List imageBytes) async {
    try {
      print('\n═══════════════════════════════════════════════════════');
      print('🔍 PASSO 1: OCR (várias variantes da imagem)');
      print('═══════════════════════════════════════════════════════\n');

      // Escolhe a variante que gera MAIS blocos classificados
      final candidates = <Uint8List>[
        imageBytes,
        _preprocessor.adjustBrightnessAndContrast(imageBytes),
        _preprocessor.applyHandwritingPreprocessing(imageBytes),
        _preprocessor.applyAdvancedPreprocessing(imageBytes),
      ];

      VisionResult? best;
      for (var i = 0; i < candidates.length; i++) {
        final lines = await _ocrService.recognizeText(
          candidates[i],
          tryFallbacks: i == 0, // só a original tenta fallbacks internos
        );
        final classified = _classifyLines(lines);
        print(
          '   variante $i → ${lines.length} linha(s) OCR, '
          '${classified.blocks.length} bloco(s)',
        );
        if (best == null ||
            classified.blocks.length > best.blocks.length ||
            (classified.blocks.length == best.blocks.length &&
                lines.length > best.rawOcrLines.length)) {
          best = classified;
        }
        // Bom o bastante
        if (best.blocks.length >= 3) break;
      }

      final result = best ??
          const VisionResult(blocks: [], rawOcrLines: []);

      print('\n📊 MELHOR RESULTADO: ${result.blocks.length} bloco(s)');
      for (final line in result.rawOcrLines) {
        print('   OCR: "$line"');
      }
      for (final b in result.blocks) {
        print('   BLOCO: ${b.type.name} → ${b.identifiedExpression}');
      }
      return result;
    } catch (e) {
      print('\n❌ ERRO NO PIPELINE DE VISÃO: $e');
      throw VisionFailure('Erro ao processar imagem: ${e.toString()}');
    }
  }

  VisionResult _classifyLines(List<OcrTextSpan> textLines) {
    final blocks = <Block>[];
    final raw = <String>[];
    for (var i = 0; i < textLines.length; i++) {
      final line = textLines[i];
      raw.add(line.text);
      final classified = _blockClassifier.classifyLine(
        recognizedText: line.text,
        position: Position(
          x: line.x,
          y: line.y,
          width: line.width,
          height: line.height,
        ),
        id: 'line_$i',
      );
      blocks.addAll(classified);
      if (classified.isEmpty) {
        print('   ⚠️  Linha não classificada: "${line.text}"');
      }
    }
    blocks.sort((a, b) => a.position.y.compareTo(b.position.y));
    return VisionResult(blocks: blocks, rawOcrLines: raw);
  }

  void dispose() {
    _ocrService.dispose();
  }
}
