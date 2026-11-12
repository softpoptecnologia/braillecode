import 'package:image/image.dart' as img;
import 'dart:math' as math;

/// Representa uma região de interesse (bloco detectado)
class DetectedRegion {
  final int x;
  final int y;
  final int width;
  final int height;
  final double confidence;

  DetectedRegion({
    required this.x,
    required this.y,
    required this.width,
    required this.height,
    required this.confidence,
  });

  img.Image extractROI(img.Image image) {
    final roiX = math.max(0, x);
    final roiY = math.max(0, y);
    final roiWidth = math.min(width, image.width - roiX);
    final roiHeight = math.min(height, image.height - roiY);
    
    return img.copyCrop(
      image,
      x: roiX,
      y: roiY,
      width: roiWidth,
      height: roiHeight,
    );
  }
}

/// Serviço para detectar blocos físicos usando contornos
class ContourDetector {
  /// Detecta blocos na imagem usando análise de contornos
  List<DetectedRegion> detectBlocks(img.Image image) {
    print('ContourDetector: Iniciando detecção de contornos...');
    
    // 1. Converte para escala de cinza
    final grayscale = img.grayscale(image);
    
    // 2. Aplica thresholding adaptativo
    final thresholded = _applyAdaptiveThreshold(grayscale);
    
    // 3. Encontra contornos
    final contours = _findContours(thresholded);
    
    // 4. Filtra contornos por tamanho e forma (blocos são retangulares)
    final regions = _filterContours(contours, image.width, image.height);
    
    print('ContourDetector: ${regions.length} blocos detectados');
    return regions;
  }

  /// Aplica thresholding adaptativo
  img.Image _applyAdaptiveThreshold(img.Image grayscale) {
    final thresholded = img.copyResize(
      grayscale,
      width: grayscale.width,
      height: grayscale.height,
    );
    
    // Calcula média local para threshold adaptativo
    final blockSize = 11;
    final c = 2; // Constante subtraída da média
    
    for (var y = 0; y < grayscale.height; y++) {
      for (var x = 0; x < grayscale.width; x++) {
        // Calcula média local
        double sum = 0;
        int count = 0;
        
        for (var dy = -blockSize ~/ 2; dy <= blockSize ~/ 2; dy++) {
          for (var dx = -blockSize ~/ 2; dx <= blockSize ~/ 2; dx++) {
            final nx = x + dx;
            final ny = y + dy;
            if (nx >= 0 && nx < grayscale.width && ny >= 0 && ny < grayscale.height) {
              final pixel = grayscale.getPixel(nx, ny);
              sum += img.getLuminance(pixel) * 255;
              count++;
            }
          }
        }
        
        final mean = sum / count;
        final pixel = grayscale.getPixel(x, y);
        final luminance = img.getLuminance(pixel) * 255;
        
        // Aplica threshold
        final newValue = luminance < (mean - c) ? 0 : 255;
        thresholded.setPixel(x, y, img.ColorRgb8(newValue, newValue, newValue));
      }
    }
    
    return thresholded;
  }

  /// Encontra contornos na imagem binária
  List<List<math.Point<int>>> _findContours(img.Image binary) {
    final contours = <List<math.Point<int>>>[];
    final visited = List.generate(
      binary.height,
      (_) => List.generate(binary.width, (_) => false),
    );
    
    for (var y = 0; y < binary.height; y++) {
      for (var x = 0; x < binary.width; x++) {
        final pixel = binary.getPixel(x, y);
        final luminance = img.getLuminance(pixel) * 255;
        
        // Se é pixel preto (0) e não foi visitado, é um contorno
        if (luminance < 128 && !visited[y][x]) {
          final contour = _traceContour(binary, visited, x, y);
          if (contour.length > 10) { // Ignora contornos muito pequenos
            contours.add(contour);
          }
        }
      }
    }
    
    return contours;
  }

  /// Rastreia um contorno a partir de um ponto inicial
  List<math.Point<int>> _traceContour(
    img.Image binary,
    List<List<bool>> visited,
    int startX,
    int startY,
  ) {
    final contour = <math.Point<int>>[];
    final stack = <math.Point<int>>[math.Point(startX, startY)];
    
    // Direções: cima, direita, baixo, esquerda, diagonais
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
      
      if (luminance >= 128) {
        continue; // Não é pixel preto
      }
      
      visited[y][x] = true;
      contour.add(point);
      
      // Adiciona vizinhos à pilha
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

  /// Filtra contornos para encontrar blocos retangulares
  List<DetectedRegion> _filterContours(
    List<List<math.Point<int>>> contours,
    int imageWidth,
    int imageHeight,
  ) {
    final regions = <DetectedRegion>[];
    
    for (final contour in contours) {
      if (contour.isEmpty) continue;
      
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
      final area = width * height;
      
      // Filtra por tamanho mínimo e máximo
      final minArea = (imageWidth * imageHeight * 0.01).round(); // 1% da imagem
      final maxArea = (imageWidth * imageHeight * 0.5).round(); // 50% da imagem
      
      if (area < minArea || area > maxArea) {
        continue;
      }
      
      // Filtra por aspect ratio (blocos são mais largos que altos)
      final aspectRatio = width / height;
      if (aspectRatio < 0.3 || aspectRatio > 10) {
        continue;
      }
      
      // Calcula confiança baseada em quão retangular é o contorno
      final rectArea = width * height;
      final contourArea = contour.length;
      final confidence = (contourArea / rectArea).clamp(0.0, 1.0);
      
      // Adiciona padding
      final padding = 10;
      regions.add(DetectedRegion(
        x: math.max(0, minX - padding),
        y: math.max(0, minY - padding),
        width: math.min(imageWidth - minX + padding, width + padding * 2),
        height: math.min(imageHeight - minY + padding, height + padding * 2),
        confidence: confidence,
      ));
    }
    
    // Remove sobreposições (mantém o maior)
    final filtered = <DetectedRegion>[];
    regions.sort((a, b) => (b.width * b.height).compareTo(a.width * a.height));
    
    for (final region in regions) {
      bool overlaps = false;
      for (final existing in filtered) {
        if (_overlaps(region, existing)) {
          overlaps = true;
          break;
        }
      }
      if (!overlaps) {
        filtered.add(region);
      }
    }
    
    // Ordena de cima para baixo
    filtered.sort((a, b) => a.y.compareTo(b.y));
    
    return filtered;
  }

  /// Verifica se duas regiões se sobrepõem
  bool _overlaps(DetectedRegion a, DetectedRegion b) {
    return !(a.x + a.width < b.x ||
        b.x + b.width < a.x ||
        a.y + a.height < b.y ||
        b.y + b.height < a.y);
  }
}

