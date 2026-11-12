import 'package:image/image.dart' as img;
import 'dart:math' as math;
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/entities/block_parameter.dart';

/// Detecta blocos analisando formas geométricas sem OCR
class ShapeDetector {
  /// Analisa uma região de imagem e tenta identificar o tipo de bloco baseado em formas
  Block? detectBlockFromShapes(img.Image roi, int regionX, int regionY, String blockId) {
    try {
      // 1. Detecta formas geométricas na ROI
      final shapes = _detectShapes(roi);
      
      // 2. Analisa padrões de formas para identificar tipo de bloco
      final blockType = _classifyByShapes(shapes, roi);
      
      if (blockType != null) {
        // Extrai parâmetros das formas detectadas
        final parameters = _extractParametersFromShapes(shapes, blockType);
        
        return Block(
          id: blockId,
          type: blockType,
          position: Position(
            x: regionX.toDouble(),
            y: regionY.toDouble(),
            width: roi.width.toDouble(),
            height: roi.height.toDouble(),
          ),
          parameters: parameters,
        );
      }
      
      return null;
    } catch (e) {
      print('ShapeDetector: Erro ao detectar blocos: $e');
      return null;
    }
  }
  
  /// Detecta formas geométricas na imagem (ovais, hexágonos, linhas, etc)
  Map<String, dynamic> _detectShapes(img.Image image) {
    final grayscale = img.grayscale(image);
    final shapes = <String, dynamic>{
      'ovals': <Map<String, int>>[],
      'hexagons': <Map<String, int>>[],
      'lines': <Map<String, int>>[],
      'rectangles': <Map<String, int>>[],
    };
    
    // Detecta contornos e analisa formas
    final contours = _findContours(grayscale);
    
    for (final contour in contours) {
      if (contour.length < 10) continue; // Ignora contornos muito pequenos
      
      // Calcula bounding box
      int minX = contour[0].x;
      int maxX = contour[0].x;
      int minY = contour[0].y;
      int maxY = contour[0].y;
      
      for (final point in contour) {
        minX = math.min(minX, point.x);
        maxX = math.max(maxX, point.x);
        minY = math.min(minY, point.y);
        maxY = math.max(maxY, point.y);
      }
      
      final width = maxX - minX;
      final height = maxY - minY;
      final centerX = (minX + maxX) ~/ 2;
      final centerY = (minY + maxY) ~/ 2;
      
      // Classifica forma baseado em aspect ratio e área
      final aspectRatio = width / height;
      final area = width * height;
      
      // Oval: aspect ratio próximo de 1, área pequena
      if (aspectRatio > 0.7 && aspectRatio < 1.4 && area < 5000) {
        shapes['ovals']!.add({
          'x': centerX,
          'y': centerY,
          'width': width,
          'height': height,
        });
      }
      // Hexágono: aspect ratio médio, área média
      else if (aspectRatio > 1.2 && aspectRatio < 3.0 && area > 2000 && area < 20000) {
        shapes['hexagons']!.add({
          'x': centerX,
          'y': centerY,
          'width': width,
          'height': height,
        });
      }
      // Linha: aspect ratio muito alto ou muito baixo
      else if ((aspectRatio > 5.0 || aspectRatio < 0.2) && area > 100) {
        shapes['lines']!.add({
          'x': centerX,
          'y': centerY,
          'width': width,
          'height': height,
        });
      }
      // Retângulo: outros casos
      else if (area > 500) {
        shapes['rectangles']!.add({
          'x': centerX,
          'y': centerY,
          'width': width,
          'height': height,
        });
      }
    }
    
    return shapes;
  }
  
  /// Encontra contornos na imagem
  List<List<math.Point<int>>> _findContours(img.Image binary) {
    final contours = <List<math.Point<int>>>[];
    final visited = List.generate(
      binary.height,
      (_) => List.generate(binary.width, (_) => false),
    );
    
    // Aplica threshold simples
    for (var y = 0; y < binary.height; y++) {
      for (var x = 0; x < binary.width; x++) {
        final pixel = binary.getPixel(x, y);
        final luminance = img.getLuminance(pixel) * 255;
        
        // Se é pixel escuro e não foi visitado, é um contorno
        if (luminance < 200 && !visited[y][x]) {
          final contour = _traceContour(binary, visited, x, y);
          if (contour.length > 5) {
            contours.add(contour);
          }
        }
      }
    }
    
    return contours;
  }
  
  /// Rastreia um contorno
  List<math.Point<int>> _traceContour(
    img.Image binary,
    List<List<bool>> visited,
    int startX,
    int startY,
  ) {
    final contour = <math.Point<int>>[];
    final stack = <math.Point<int>>[math.Point(startX, startY)];
    
    final directions = [
      math.Point(0, -1), math.Point(1, -1), math.Point(1, 0),
      math.Point(1, 1), math.Point(0, 1), math.Point(-1, 1),
      math.Point(-1, 0), math.Point(-1, -1),
    ];
    
    while (stack.isNotEmpty) {
      final point = stack.removeLast();
      final x = point.x;
      final y = point.y;
      
      if (x < 0 || x >= binary.width || y < 0 || y >= binary.height) {
        continue;
      }
      
      if (visited[y][x]) {
        continue;
      }
      
      final pixel = binary.getPixel(x, y);
      final luminance = img.getLuminance(pixel) * 255;
      
      if (luminance >= 200) {
        continue;
      }
      
      visited[y][x] = true;
      contour.add(point);
      
      for (final dir in directions) {
        final nx = x + dir.x;
        final ny = y + dir.y;
        if (nx >= 0 && nx < binary.width && ny >= 0 && ny < binary.height) {
          if (!visited[ny][nx]) {
            stack.add(math.Point(nx, ny));
          }
        }
      }
    }
    
    return contour;
  }
  
  /// Classifica tipo de bloco baseado nas formas detectadas, tamanho e proporção
  BlockType? _classifyByShapes(Map<String, dynamic> shapes, img.Image image) {
    final ovals = shapes['ovals'] as List;
    final hexagons = shapes['hexagons'] as List;
    final lines = shapes['lines'] as List;
    final rectangles = shapes['rectangles'] as List;
    
    final aspectRatio = image.width / image.height;
    final area = image.width * image.height;
    
    // START: Bloco muito largo no topo (aspect ratio alto, largura grande)
    if (aspectRatio > 3.0 && image.width > 500) {
      return BlockType.start;
    }
    
    // ASSIGNMENT: Bloco largo com múltiplos elementos (ovais ou linhas)
    // Padrão típico: A = N (dois elementos separados por linha/sinal)
    if (aspectRatio > 2.5 && image.width > 400) {
      // Se tem ovais ou linhas horizontais, provavelmente é atribuição
      if (ovals.length >= 2 || (lines.length >= 1 && aspectRatio > 3.0)) {
        return BlockType.assignment;
      }
      // Bloco largo sem formas específicas também pode ser atribuição
      if (rectangles.length >= 1 && aspectRatio > 3.5) {
        return BlockType.assignment;
      }
    }
    
    // CONDITIONAL: Hexágono detectado
    if (hexagons.isNotEmpty) {
      return BlockType.conditional;
    }
    
    // OUTPUT: Bloco pequeno/quadrado ou retângulo vertical
    // Aspect ratio entre 0.8 e 2.0, área pequena
    if (aspectRatio >= 0.8 && aspectRatio <= 2.0) {
      if (area < 50000 || (rectangles.length == 1 && ovals.length <= 2)) {
        return BlockType.output;
      }
    }
    
    // OUTPUT (fallback): Bloco pequeno
    if (area < 30000 && aspectRatio < 2.5) {
      return BlockType.output;
    }
    
    // ASSIGNMENT (fallback): Bloco muito largo sem outras características
    if (aspectRatio > 3.0) {
      return BlockType.assignment;
    }
    
    // Default: OUTPUT para blocos não identificados
    return BlockType.output;
  }
  
  /// Extrai parâmetros das formas detectadas
  List<BlockParameter> _extractParametersFromShapes(Map<String, dynamic> shapes, BlockType type) {
    final parameters = <BlockParameter>[];
    
    if (type == BlockType.assignment) {
      final ovals = shapes['ovals'] as List;
      if (ovals.length >= 2) {
        // Primeiro oval = variável de destino
        // Segundo oval = variável de origem
        parameters.add(BlockParameter(name: 'var1', value: 'A')); // Placeholder
        parameters.add(BlockParameter(name: 'var2', value: 'N')); // Placeholder
      }
    } else if (type == BlockType.conditional) {
      final ovals = shapes['ovals'] as List;
      if (ovals.length >= 2) {
        parameters.add(BlockParameter(name: 'var1', value: 'A'));
        parameters.add(BlockParameter(name: 'var2', value: 'B'));
      }
    }
    
    return parameters;
  }
}

