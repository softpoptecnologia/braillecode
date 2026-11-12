import 'dart:typed_data';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/entities/block_parameter.dart';
import 'package:brillecode/features/scanner/data/services/mlkit_ocr_service.dart';

/// Serviço de visão computacional usando Google ML Kit
/// 
/// OCR simples que retorna textos reconhecidos com suas coordenadas
class VisionService {
  VisionService();

  final MLKitOCRService _ocrService = MLKitOCRService();

  /// Detecta blocos - OCR SIMPLES: Apenas retorna textos reconhecidos com coordenadas
  Future<List<Block>> detectBlocks(Uint8List imageBytes) async {
    try {
      print('\n=== OCR SIMPLES: RECONHECIMENTO DE TEXTO ===\n');
      
      // Reconhece texto na imagem
      final textElements = await _ocrService.recognizeText(imageBytes);
      
      if (textElements.isEmpty) {
        print('>>> ⚠️ Nenhum texto reconhecido');
        return [];
      }
      
      // Cria blocos simples com os textos reconhecidos
      final blocks = <Block>[];
      int blockId = 0;
      
      for (final element in textElements) {
        final text = element.text.trim();
        if (text.isEmpty) continue;
        
        final box = element.boundingBox;
        final position = Position(
          x: box.left,
          y: box.top,
          width: box.width,
          height: box.height,
        );
        
        // Cria bloco simples com o texto reconhecido
        blocks.add(Block(
          id: 'text_${blockId++}',
          type: BlockType.output,
          position: position,
          parameters: [BlockParameter(name: text)],
        ));
        
        print('>>> Texto: "$text" em (${box.left}, ${box.top})');
      }
      
      // Ordena por posição Y (de cima para baixo)
      blocks.sort((a, b) => a.position.y.compareTo(b.position.y));
      
      print('\n>>> ✅ Total: ${blocks.length} texto(s) reconhecido(s)');
      return blocks;
      
    } catch (e) {
      print('\n>>> ERRO: $e');
      throw VisionFailure('Erro ao processar imagem: ${e.toString()}');
    }
  }

  void dispose() {
    _ocrService.dispose();
  }
}
