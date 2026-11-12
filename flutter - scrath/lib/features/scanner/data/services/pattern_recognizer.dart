import 'package:image/image.dart' as img;
import 'dart:math' as math;

/// Reconhece letras usando análise de padrões de pixels (visão computacional pura)
class PatternRecognizer {
  /// Extrai letras da imagem analisando padrões de pixels
  List<String> recognizeLetters(img.Image image) {
    final letters = <String>[];
    
    // Converte para escala de cinza
    final grayscale = img.grayscale(image);
    
    // Aplica threshold simples para binarizar
    final binary = _binarize(grayscale);
    
    // Encontra regiões de texto (blobs de pixels escuros)
    final textRegions = _findTextRegions(binary);
    
    // Para cada região, tenta reconhecer a letra
    for (final region in textRegions) {
      final letter = _recognizeLetter(binary, region);
      if (letter != null && !letters.contains(letter)) {
        letters.add(letter);
      }
    }
    
    return letters;
  }
  
  /// Binariza a imagem (preto = texto, branco = fundo)
  img.Image _binarize(img.Image grayscale) {
    // Calcula threshold adaptativo
    final histogram = List<int>.filled(256, 0);
    int total = 0;
    
    for (var y = 0; y < grayscale.height; y++) {
      for (var x = 0; x < grayscale.width; x++) {
        final lum = (img.getLuminance(grayscale.getPixel(x, y)) * 255).round();
        histogram[lum]++;
        total += lum;
      }
    }
    
    final avg = total / (grayscale.width * grayscale.height);
    final threshold = (avg * 0.7).round().clamp(50, 200);
    
    // Aplica threshold
    final binary = img.copyResize(grayscale, width: grayscale.width, height: grayscale.height);
    for (var y = 0; y < binary.height; y++) {
      for (var x = 0; x < binary.width; x++) {
        final lum = (img.getLuminance(binary.getPixel(x, y)) * 255).round();
        final value = lum < threshold ? 0 : 255;
        binary.setPixel(x, y, img.ColorRgb8(value, value, value));
      }
    }
    
    return binary;
  }
  
  /// Encontra regiões de texto (blobs conectados)
  List<Map<String, int>> _findTextRegions(img.Image binary) {
    final regions = <Map<String, int>>[];
    final visited = List.generate(
      binary.height,
      (_) => List.generate(binary.width, (_) => false),
    );
    
    for (var y = 0; y < binary.height; y++) {
      for (var x = 0; x < binary.width; x++) {
        if (visited[y][x]) continue;
        
        final lum = (img.getLuminance(binary.getPixel(x, y)) * 255).round();
        if (lum < 128) { // Pixel escuro (texto)
          final region = _floodFill(binary, visited, x, y);
          if (region['area']! > 50 && region['area']! < 5000) {
            regions.add(region);
          }
        }
      }
    }
    
    return regions;
  }
  
  /// Flood fill para encontrar blob conectado
  Map<String, int> _floodFill(
    img.Image binary,
    List<List<bool>> visited,
    int startX,
    int startY,
  ) {
    int minX = startX, maxX = startX;
    int minY = startY, maxY = startY;
    int area = 0;
    
    final stack = <math.Point<int>>[math.Point(startX, startY)];
    
    while (stack.isNotEmpty) {
      final point = stack.removeLast();
      final x = point.x;
      final y = point.y;
      
      if (x < 0 || x >= binary.width || y < 0 || y >= binary.height) continue;
      if (visited[y][x]) continue;
      
      final lum = (img.getLuminance(binary.getPixel(x, y)) * 255).round();
      if (lum >= 128) continue; // Não é pixel escuro
      
      visited[y][x] = true;
      area++;
      
      minX = math.min(minX, x);
      maxX = math.max(maxX, x);
      minY = math.min(minY, y);
      maxY = math.max(maxY, y);
      
      // Adiciona vizinhos
      stack.add(math.Point(x + 1, y));
      stack.add(math.Point(x - 1, y));
      stack.add(math.Point(x, y + 1));
      stack.add(math.Point(x, y - 1));
    }
    
    return {
      'x': minX,
      'y': minY,
      'width': maxX - minX + 1,
      'height': maxY - minY + 1,
      'area': area,
    };
  }
  
  /// Reconhece letra em uma região usando análise de padrões
  String? _recognizeLetter(img.Image binary, Map<String, int> region) {
    final x = region['x']!;
    final y = region['y']!;
    final width = region['width']!;
    final height = region['height']!;
    
    // Extrai a região
    final roi = img.copyCrop(binary, x: x, y: y, width: width, height: height);
    
    // Normaliza tamanho para comparação
    final normalized = img.copyResize(roi, width: 32, height: 32);
    
    // Calcula características da letra
    final features = _extractFeatures(normalized);
    
    // Compara com templates de letras conhecidas
    return _matchTemplate(features, width, height);
  }
  
  /// Extrai características da imagem (densidade, linhas, curvas)
  Map<String, double> _extractFeatures(img.Image image) {
    int darkPixels = 0;
    int totalPixels = 0;
    int horizontalLines = 0;
    int verticalLines = 0;
    
    for (var y = 0; y < image.height; y++) {
      for (var x = 0; x < image.width; x++) {
        final lum = (img.getLuminance(image.getPixel(x, y)) * 255).round();
        totalPixels++;
        
        if (lum < 128) {
          darkPixels++;
          
          // Detecta linhas horizontais
          if (x > 0 && x < image.width - 1) {
            final left = (img.getLuminance(image.getPixel(x - 1, y)) * 255).round() < 128;
            final right = (img.getLuminance(image.getPixel(x + 1, y)) * 255).round() < 128;
            if (left && right) horizontalLines++;
          }
          
          // Detecta linhas verticais
          if (y > 0 && y < image.height - 1) {
            final top = (img.getLuminance(image.getPixel(x, y - 1)) * 255).round() < 128;
            final bottom = (img.getLuminance(image.getPixel(x, y + 1)) * 255).round() < 128;
            if (top && bottom) verticalLines++;
          }
        }
      }
    }
    
    final density = darkPixels / totalPixels;
    
    return {
      'density': density,
      'horizontalLines': horizontalLines / totalPixels,
      'verticalLines': verticalLines / totalPixels,
      'aspectRatio': image.width / image.height,
    };
  }
  
  /// Compara características com templates de letras
  String? _matchTemplate(Map<String, double> features, int width, int height) {
    final aspectRatio = width / height;
    final density = features['density']!;
    final hLines = features['horizontalLines']!;
    final vLines = features['verticalLines']!;
    
    // A: Triângulo, linhas verticais nas laterais, linha horizontal no meio
    if (aspectRatio > 0.6 && aspectRatio < 1.2 && density > 0.2 && density < 0.6) {
      if (vLines > 0.01 && hLines > 0.005) {
        return 'A';
      }
    }
    
    // B: Duas curvas, linhas verticais
    if (aspectRatio > 0.5 && aspectRatio < 1.0 && density > 0.3 && density < 0.7) {
      if (vLines > 0.01) {
        return 'B';
      }
    }
    
    // N: Duas linhas verticais, uma diagonal
    if (aspectRatio > 0.7 && aspectRatio < 1.3 && density > 0.2 && density < 0.5) {
      if (vLines > 0.015) {
        return 'N';
      }
    }
    
    // P: Linha vertical + curva no topo
    if (aspectRatio > 0.5 && aspectRatio < 1.0 && density > 0.25 && density < 0.6) {
      if (vLines > 0.01 && hLines > 0.005) {
        return 'P';
      }
    }
    
    // C: Curva aberta
    if (aspectRatio > 0.7 && aspectRatio < 1.3 && density > 0.2 && density < 0.5) {
      if (vLines < 0.01 && hLines < 0.01) {
        return 'C';
      }
    }
    
    // Se não reconheceu, tenta por tamanho/forma simples
    if (aspectRatio > 0.8 && aspectRatio < 1.2 && density > 0.15) {
      // Forma compacta pode ser O, D, Q
      if (density > 0.3) return 'O';
    }
    
    return null;
  }
}

