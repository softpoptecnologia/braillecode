import 'dart:typed_data';
import 'dart:io';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';
import 'package:image/image.dart' as img;
import 'package:path_provider/path_provider.dart';
import 'package:path/path.dart' as path;

/// Serviço de OCR usando Google ML Kit
/// 
/// Este serviço usa o Google ML Kit para reconhecer texto em imagens,
/// especialmente útil para extrair letras e símbolos dos blocos físicos.
/// 
/// ⚠️ Não funciona no web - apenas iOS e Android
class MLKitOCRService {
  final TextRecognizer? _textRecognizer;
  bool _isDisposed = false;

  MLKitOCRService() : _textRecognizer = kIsWeb ? null : TextRecognizer(script: TextRecognitionScript.latin);

  /// Reconhece texto em uma imagem (Uint8List)
  /// 
  /// Retorna uma lista de textos reconhecidos com suas posições
  /// Usa a imagem original diretamente sem pré-processamento
  Future<List<TextElement>> recognizeText(Uint8List imageBytes) async {
    if (_isDisposed) {
      throw StateError('MLKitOCRService já foi descartado');
    }

    // Google ML Kit não funciona no web
    if (kIsWeb) {
      print('>>> ML Kit OCR: ⚠️ Google ML Kit não é suportado no web');
      print('>>> ML Kit OCR: Retornando lista vazia. Use uma alternativa web como Tesseract.js');
      return [];
    }

    try {
      print('>>> ML Kit OCR: Iniciando reconhecimento de texto...');
      print('>>> ML Kit OCR: Tamanho da imagem: ${imageBytes.length} bytes');
      
      // Usa a imagem original diretamente (sem pré-processamento)
      // Salva temporariamente para criar InputImage
      // ML Kit requer InputImage.fromFilePath para imagens PNG/JPG
      final tempFile = await _saveTempImage(imageBytes);
      print('>>> ML Kit OCR: Arquivo temporário criado: ${tempFile.path}');
      
      try {
        if (_textRecognizer == null) {
          throw StateError('TextRecognizer não inicializado (web não suportado)');
        }
        
        // Cria InputImage a partir do arquivo
        final inputImage = InputImage.fromFilePath(tempFile.path);
        print('>>> ML Kit OCR: InputImage criado, processando...');
        
        // Processa a imagem
        final recognizedText = await _textRecognizer.processImage(inputImage);
        print('>>> ML Kit OCR: Processamento concluído');
        print('>>> ML Kit OCR: Texto completo: "${recognizedText.text}"');
        
        // Extrai todos os elementos de texto com suas coordenadas
        final elements = <TextElement>[];
        for (final block in recognizedText.blocks) {
          for (final line in block.lines) {
            for (final element in line.elements) {
              if (element.text.isNotEmpty) {
                final box = element.boundingBox;
                print('>>> OCR: "${element.text}" em (${box.left}, ${box.top}) tamanho: ${box.width}x${box.height}');
                elements.add(element);
              }
            }
          }
        }
        
        print('>>> ML Kit OCR: ✅ ${elements.length} texto(s) reconhecido(s)');
        
        return elements;
      } catch (e, stackTrace) {
        print('>>> ERRO no ML Kit OCR durante processamento: $e');
        print('>>> Stack trace: $stackTrace');
        rethrow;
      } finally {
        // Remove arquivo temporário
        try {
          await tempFile.delete();
          print('>>> ML Kit OCR: Arquivo temporário removido');
        } catch (e) {
          print('>>> AVISO: Não foi possível deletar arquivo temporário: $e');
        }
      }
    } catch (e, stackTrace) {
      print('>>> ERRO FATAL no ML Kit OCR: $e');
      print('>>> Stack trace completo: $stackTrace');
      rethrow;
    }
  }

  /// Reconhece texto em uma ROI específica (região de interesse)
  /// 
  /// Útil para processar apenas uma parte da imagem (um bloco detectado)
  Future<List<String>> recognizeTextInROI(
    Uint8List imageBytes,
    int roiX,
    int roiY,
    int roiWidth,
    int roiHeight,
  ) async {
    try {
      // Decodifica a imagem completa
      final fullImage = img.decodeImage(imageBytes);
      if (fullImage == null) {
        print('>>> ERRO: Não foi possível decodificar imagem');
        return [];
      }

      // Extrai a ROI
      final roi = img.copyCrop(
        fullImage,
        x: roiX,
        y: roiY,
        width: roiWidth,
        height: roiHeight,
      );

      // Converte ROI para bytes
      final roiBytes = Uint8List.fromList(img.encodePng(roi));

      // Reconhece texto na ROI
      final elements = await recognizeText(roiBytes);

      // Extrai apenas os textos (sem posições)
      return elements
          .map((e) => e.text.trim())
          .where((t) => t.isNotEmpty)
          .toList();
    } catch (e) {
      print('>>> ERRO ao reconhecer texto na ROI: $e');
      return [];
    }
  }

  /// Extrai letras de uma imagem usando OCR
  /// 
  /// Filtra apenas letras maiúsculas (A-Z) e números (0-9)
  Future<List<String>> extractLetters(Uint8List imageBytes) async {
    try {
      final elements = await recognizeText(imageBytes);
      
      final letters = <String>[];
      final letterRegex = RegExp(r'^[A-Z0-9]$');
      
      for (final element in elements) {
        final rawText = element.text;
        if (rawText.isEmpty) continue;
        final elementText = rawText.trim().toUpperCase();
        
        // Se é uma única letra/número, adiciona
        if (letterRegex.hasMatch(elementText)) {
          letters.add(elementText);
        } else {
          // Se tem múltiplos caracteres, tenta extrair letras individuais
          for (final char in elementText.split('')) {
            if (letterRegex.hasMatch(char)) {
              letters.add(char);
            }
          }
        }
      }
      
      // Remove duplicatas mantendo ordem
      final uniqueLetters = <String>[];
      for (final letter in letters) {
        if (!uniqueLetters.contains(letter)) {
          uniqueLetters.add(letter);
        }
      }
      
      print('>>> ML Kit OCR: ${uniqueLetters.length} letra(s) extraída(s): ${uniqueLetters.join(", ")}');
      return uniqueLetters;
    } catch (e) {
      print('>>> ERRO ao extrair letras: $e');
      return [];
    }
  }

  /// Extrai letras de uma ROI específica
  Future<List<String>> extractLettersFromROI(
    Uint8List imageBytes,
    int roiX,
    int roiY,
    int roiWidth,
    int roiHeight,
  ) async {
    try {
      print('>>> ML Kit OCR: Extraindo letras da ROI: ($roiX, $roiY) ${roiWidth}x$roiHeight');
      
      // Decodifica a imagem completa
      final fullImage = img.decodeImage(imageBytes);
      if (fullImage == null) {
        print('>>> ERRO: Não foi possível decodificar imagem completa');
        return [];
      }

      print('>>> ML Kit OCR: Imagem decodificada: ${fullImage.width}x${fullImage.height}');
      
      // Valida coordenadas da ROI
      final validX = roiX.clamp(0, fullImage.width - 1);
      final validY = roiY.clamp(0, fullImage.height - 1);
      final validWidth = (roiX + roiWidth).clamp(0, fullImage.width) - validX;
      final validHeight = (roiY + roiHeight).clamp(0, fullImage.height) - validY;
      
      if (validWidth <= 0 || validHeight <= 0) {
        print('>>> ERRO: ROI inválida após validação');
        return [];
      }

      print('>>> ML Kit OCR: ROI validada: ($validX, $validY) ${validWidth}x$validHeight');

      // Extrai a ROI
      final roi = img.copyCrop(
        fullImage,
        x: validX,
        y: validY,
        width: validWidth,
        height: validHeight,
      );

      print('>>> ML Kit OCR: ROI extraída: ${roi.width}x${roi.height}');

      // Converte ROI para bytes
      final roiBytes = Uint8List.fromList(img.encodePng(roi));
      print('>>> ML Kit OCR: ROI convertida para bytes: ${roiBytes.length} bytes');

      // Extrai letras da ROI
      final letters = await extractLetters(roiBytes);
      print('>>> ML Kit OCR: ${letters.length} letra(s) extraída(s) da ROI');
      return letters;
    } catch (e, stackTrace) {
      print('>>> ERRO ao extrair letras da ROI: $e');
      print('>>> Stack trace: $stackTrace');
      return [];
    }
  }


  /// Salva imagem temporariamente para criar InputImage
  /// 
  /// ML Kit requer InputImage.fromFilePath para imagens PNG/JPG
  Future<File> _saveTempImage(Uint8List imageBytes) async {
    try {
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      final tempFile = File(path.join(tempDir.path, 'mlkit_temp_$timestamp.png'));
      
      print('>>> ML Kit OCR: Salvando imagem temporária em: ${tempFile.path}');
      await tempFile.writeAsBytes(imageBytes);
      
      // Verifica se o arquivo foi criado
      if (await tempFile.exists()) {
        final fileSize = await tempFile.length();
        print('>>> ML Kit OCR: Arquivo criado com sucesso: $fileSize bytes');
      } else {
        print('>>> ERRO: Arquivo temporário não foi criado!');
        throw Exception('Falha ao criar arquivo temporário');
      }
      
      return tempFile;
    } catch (e, stackTrace) {
      print('>>> ERRO ao salvar imagem temporária: $e');
      print('>>> Stack trace: $stackTrace');
      rethrow;
    }
  }

  /// Libera recursos do reconhecedor de texto
  void dispose() {
    if (!_isDisposed) {
      _textRecognizer?.close();
      _isDisposed = true;
    }
  }
}

