import 'dart:typed_data';
import 'package:image/image.dart' as img;

/// Serviço responsável por pré-processar imagens antes do reconhecimento
class ImagePreprocessor {
  /// Ajusta luminosidade e contraste da imagem
  Uint8List adjustBrightnessAndContrast(Uint8List imageBytes) {
    print('ImagePreprocessor: Decodificando imagem...');
    final image = img.decodeImage(imageBytes);
    if (image == null) {
      print('ImagePreprocessor: ERRO - Não foi possível decodificar a imagem');
      return imageBytes;
    }
    print('ImagePreprocessor: Imagem decodificada: ${image.width}x${image.height}');

    // Converte para escala de cinza
    final grayscale = img.grayscale(image);
    print('ImagePreprocessor: Convertido para escala de cinza');

    // Calcula luminância média para ajustar parâmetros
    double totalLuminance = 0;
    int pixelCount = 0;
    for (var y = 0; y < grayscale.height; y++) {
      for (var x = 0; x < grayscale.width; x++) {
        final pixel = grayscale.getPixel(x, y);
        totalLuminance += img.getLuminance(pixel);
        pixelCount++;
      }
    }
    final avgLuminance = totalLuminance / pixelCount;
    final normalizedAvg = avgLuminance / 255.0;
    print('ImagePreprocessor: Luminância média: ${avgLuminance.toStringAsFixed(1)} (normalizada: ${normalizedAvg.toStringAsFixed(2)})');

    // Ajusta contraste e brilho baseado na luminância média
    // Se muito clara (> 0.8), reduz brilho e aumenta contraste
    // Se muito escura (< 0.3), aumenta brilho
    final brightness = normalizedAvg > 0.8 
        ? -0.3  // Imagem muito clara - reduz brilho
        : normalizedAvg < 0.3
            ? 0.3  // Imagem escura - aumenta brilho
            : 0.1; // Caso normal
    
    final contrast = normalizedAvg > 0.8 
        ? 2.0  // Imagem muito clara - aumenta contraste
        : 1.5; // Caso normal
    
    final contrasted = img.adjustColor(
      grayscale,
      contrast: contrast,
      brightness: brightness,
      gamma: normalizedAvg > 0.8 ? 1.2 : 0.8, // Gamma ajustado para imagens claras
    );
    print('ImagePreprocessor: Contraste ($contrast) e brilho ($brightness) ajustados');

    // Aplica sharpening para melhorar definição de texto
    final sharpened = img.convolution(contrasted, filter: [
      0, -1, 0,
      -1, 5, -1,
      0, -1, 0,
    ]);
    print('ImagePreprocessor: Sharpening aplicado');

    return Uint8List.fromList(img.encodePng(sharpened));
  }

  /// Aplica thresholding binário para melhorar detecção de texto
  Uint8List applyThresholding(Uint8List imageBytes) {
    print('ImagePreprocessor: Aplicando thresholding...');
    final image = img.decodeImage(imageBytes);
    if (image == null) {
      print('ImagePreprocessor: ERRO - Não foi possível decodificar para thresholding');
      return imageBytes;
    }

    final grayscale = img.grayscale(image);
    print('ImagePreprocessor: Convertido para escala de cinza para thresholding');
    
    // Calcula threshold adaptativo usando Otsu ou média
    double totalLuminance = 0;
    int pixelCount = 0;
    final luminanceValues = <int>[];
    
    for (var y = 0; y < grayscale.height; y++) {
      for (var x = 0; x < grayscale.width; x++) {
        final pixel = grayscale.getPixel(x, y);
        final luminance = img.getLuminance(pixel);
        final luminanceInt = (luminance * 255).round();
        luminanceValues.add(luminanceInt);
        totalLuminance += luminance;
        pixelCount++;
      }
    }
    
    final averageLuminance = totalLuminance / pixelCount;
    final normalizedAvg = averageLuminance;
    
    // Usa método de Otsu simplificado ou média
    // Para texto manuscrito, threshold mais baixo geralmente funciona melhor
    final thresholdValue = (normalizedAvg * 0.7).clamp(80.0, 180.0); // Threshold em 0-255
    print('ImagePreprocessor: Threshold calculado: ${thresholdValue.toStringAsFixed(1)} (média: ${averageLuminance.toStringAsFixed(1)})');

    // Aplica threshold binário (invertido para texto escuro em fundo claro)
    final thresholded = img.copyResize(grayscale, width: grayscale.width, height: grayscale.height);
    for (var y = 0; y < thresholded.height; y++) {
      for (var x = 0; x < thresholded.width; x++) {
        final pixel = thresholded.getPixel(x, y);
        final luminance = img.getLuminance(pixel);
        final luminanceInt = (luminance * 255).round().clamp(0, 255);
        // Inverte: se mais escuro que threshold, vira preto (0), senão branco (255)
        final newValue = (luminanceInt < thresholdValue ? 0 : 255).clamp(0, 255);
        thresholded.setPixel(x, y, img.ColorRgb8(newValue, newValue, newValue));
      }
    }
    print('ImagePreprocessor: Thresholding binário aplicado');

    return Uint8List.fromList(img.encodePng(thresholded));
  }
  
  /// Aplica múltiplas técnicas de pré-processamento para melhorar OCR de texto manuscrito
  Uint8List applyAggressivePreprocessing(Uint8List imageBytes) {
    print('ImagePreprocessor: Aplicando pré-processamento agressivo para texto manuscrito...');
    final image = img.decodeImage(imageBytes);
    if (image == null) {
      return imageBytes;
    }
    
    // 1. Aumenta resolução primeiro (texto manuscrito precisa de mais resolução)
    var processed = img.copyResize(
      image,
      width: (image.width * 2.0).round(),
      height: (image.height * 2.0).round(),
      maintainAspect: true,
    );
    
    // 2. Converte para escala de cinza
    processed = img.grayscale(processed);
    
    // 3. Aplica desfoque gaussiano leve para reduzir ruído
    processed = img.gaussianBlur(processed, radius: 1);
    
    // 4. Aumenta contraste MUITO drasticamente para texto manuscrito
    processed = img.adjustColor(
      processed,
      contrast: 3.0, // Aumentado de 2.5 para 3.0
      brightness: -0.3, // Reduzido de -0.2 para -0.3
      gamma: 0.7, // Reduzido de 1.5 para 0.7 (escurece mais)
      saturation: 0.0, // Remove saturação
    );
    
    // 5. Aplica sharpening MUITO agressivo para texto manuscrito
    processed = img.convolution(processed, filter: [
      0, -3, 0,
      -3, 15, -3,
      0, -3, 0,
    ]);
    
    // 6. Thresholding adaptativo melhorado (método de Otsu simplificado)
    final thresholded = img.copyResize(processed, width: processed.width, height: processed.height);
    
    // Calcula histograma
    final histogram = List<int>.filled(256, 0);
    double totalLum = 0;
    int count = 0;
    
    for (var y = 0; y < processed.height; y++) {
      for (var x = 0; x < processed.width; x++) {
        final lum = (img.getLuminance(processed.getPixel(x, y)) * 255).round().clamp(0, 255);
        histogram[lum]++;
        totalLum += lum;
        count++;
      }
    }
    
    final avg = totalLum / count;
    
    // Método de Otsu simplificado para encontrar melhor threshold
    double maxVariance = 0;
    int bestThreshold = avg.round();
    
    for (int t = 50; t < 200; t++) {
      int w0 = 0, w1 = 0;
      double sum0 = 0, sum1 = 0;
      
      for (int i = 0; i < 256; i++) {
        if (i < t) {
          w0 += histogram[i];
          sum0 += i * histogram[i];
        } else {
          w1 += histogram[i];
          sum1 += i * histogram[i];
        }
      }
      
      if (w0 == 0 || w1 == 0) continue;
      
      final mean0 = sum0 / w0;
      final mean1 = sum1 / w1;
      final variance = w0 * w1 * (mean0 - mean1) * (mean0 - mean1);
      
      if (variance > maxVariance) {
        maxVariance = variance;
        bestThreshold = t;
      }
    }
    
    print('ImagePreprocessor: Threshold Otsu calculado: $bestThreshold (média: ${avg.toStringAsFixed(1)})');
    
    // Aplica threshold com inversão (texto escuro em fundo claro)
    for (var y = 0; y < thresholded.height; y++) {
      for (var x = 0; x < thresholded.width; x++) {
        final lum = (img.getLuminance(thresholded.getPixel(x, y)) * 255).round().clamp(0, 255);
        final newValue = (lum < bestThreshold ? 0 : 255).clamp(0, 255);
        thresholded.setPixel(x, y, img.ColorRgb8(newValue, newValue, newValue));
      }
    }
    
    print('ImagePreprocessor: Pré-processamento agressivo concluído (${thresholded.width}x${thresholded.height})');
    return Uint8List.fromList(img.encodePng(thresholded));
  }
  
  /// Pré-processamento específico para texto manuscrito (sem thresholding binário)
  Uint8List applyHandwritingPreprocessing(Uint8List imageBytes) {
    print('ImagePreprocessor: Aplicando pré-processamento para texto manuscrito (sem thresholding)...');
    final image = img.decodeImage(imageBytes);
    if (image == null) {
      return imageBytes;
    }
    
    // Aumenta resolução
    var processed = img.copyResize(
      image,
      width: (image.width * 2.5).round(),
      height: (image.height * 2.5).round(),
      maintainAspect: true,
    );
    
    // Escala de cinza
    processed = img.grayscale(processed);
    
    // Ajuste de contraste e brilho otimizado para manuscrito
    processed = img.adjustColor(
      processed,
      contrast: 2.8,
      brightness: -0.15,
      gamma: 0.8,
    );
    
    // Sharpening moderado (muito agressivo pode criar artefatos)
    processed = img.convolution(processed, filter: [
      0, -1, 0,
      -1, 6, -1,
      0, -1, 0,
    ]);
    
    print('ImagePreprocessor: Pré-processamento manuscrito concluído (${processed.width}x${processed.height})');
    return Uint8List.fromList(img.encodePng(processed));
  }

  /// Pré-processamento avançado com filtros de suavização e realce de contraste
  /// Baseado em técnicas de processamento de imagem para melhorar OCR
  /// Aplica: suavização gaussiana → realce de contraste adaptativo → sharpening leve
  Uint8List applyAdvancedPreprocessing(Uint8List imageBytes) {
    print('ImagePreprocessor: Aplicando pré-processamento avançado (suavização + contraste)...');
    final image = img.decodeImage(imageBytes);
    if (image == null) {
      print('ImagePreprocessor: ERRO - Não foi possível decodificar a imagem');
      return imageBytes;
    }
    
    print('ImagePreprocessor: Imagem original: ${image.width}x${image.height}');
    
    // 1. Aumenta resolução para capturar mais detalhes
    var processed = img.copyResize(
      image,
      width: (image.width * 2.0).round(),
      height: (image.height * 2.0).round(),
      maintainAspect: true,
    );
    print('ImagePreprocessor: Resolução aumentada para ${processed.width}x${processed.height}');
    
    // 2. Converte para escala de cinza
    processed = img.grayscale(processed);
    print('ImagePreprocessor: Convertido para escala de cinza');
    
    // 3. FILTRO DE SUAVIZAÇÃO GAUSSIANA (reduz ruído antes do realce)
    // Aplica blur leve para remover ruído sem perder detalhes do texto
    processed = img.gaussianBlur(processed, radius: 1);
    print('ImagePreprocessor: Filtro de suavização gaussiana aplicado (radius: 1)');
    
    // 4. REALCE DE CONTRASTE ADAPTATIVO
    // Calcula estatísticas da imagem para ajuste adaptativo
    double totalLum = 0;
    int pixelCount = 0;
    int minLum = 255;
    int maxLum = 0;
    
    for (var y = 0; y < processed.height; y++) {
      for (var x = 0; x < processed.width; x++) {
        final lum = (img.getLuminance(processed.getPixel(x, y)) * 255).round().clamp(0, 255);
        totalLum += lum;
        pixelCount++;
        if (lum < minLum) minLum = lum;
        if (lum > maxLum) maxLum = lum;
      }
    }
    
    final avgLum = totalLum / pixelCount;
    final dynamicRange = maxLum - minLum;
    final normalizedAvg = avgLum / 255.0;
    
    print('ImagePreprocessor: Estatísticas - Média: ${avgLum.toStringAsFixed(1)}, Range: $dynamicRange, Normalizada: ${normalizedAvg.toStringAsFixed(2)}');
    
    // Ajusta contraste baseado no range dinâmico
    // Se range é pequeno (< 100), aumenta contraste mais agressivamente
    final contrastFactor = dynamicRange < 100 
        ? 2.5  // Imagem com pouco contraste - aumenta muito
        : dynamicRange < 150
            ? 2.0  // Contraste médio
            : 1.5; // Já tem bom contraste - ajuste leve
    
    // Ajusta brilho baseado na média
    final brightnessFactor = normalizedAvg > 0.7
        ? -0.2  // Imagem clara - reduz brilho
        : normalizedAvg < 0.3
            ? 0.2   // Imagem escura - aumenta brilho
            : 0.0;  // Caso normal
    
    // Aplica realce de contraste adaptativo
    processed = img.adjustColor(
      processed,
      contrast: contrastFactor,
      brightness: brightnessFactor,
      gamma: normalizedAvg > 0.7 ? 1.1 : 0.9, // Gamma ajustado
      saturation: 0.0, // Remove cor
    );
    print('ImagePreprocessor: Realce de contraste aplicado (contraste: $contrastFactor, brilho: $brightnessFactor)');
    
    // 5. SHARPENING LEVE (após suavização e contraste)
    // Aplica sharpening moderado para realçar bordas do texto
    processed = img.convolution(processed, filter: [
      0, -1, 0,
      -1, 5, -1,
      0, -1, 0,
    ]);
    print('ImagePreprocessor: Sharpening leve aplicado');
    
    print('ImagePreprocessor: Pré-processamento avançado concluído');
    return Uint8List.fromList(img.encodePng(processed));
  }

  /// Redimensiona imagem mantendo proporção
  /// Para OCR, imagens maiores geralmente funcionam melhor
  Uint8List resizeImage(Uint8List imageBytes, {int? maxWidth, int? maxHeight}) {
    final image = img.decodeImage(imageBytes);
    if (image == null) {
      return imageBytes;
    }

    maxWidth ??= 3000;
    maxHeight ??= 3000;

    // Se a imagem for muito pequena, aumenta ela
    if (image.width < 1000 || image.height < 1000) {
      final scaleFactor = (1000 / image.width).clamp(1.0, 4.0);
      final newWidth = (image.width * scaleFactor).round();
      final newHeight = (image.height * scaleFactor).round();
      
      final resized = img.copyResize(
        image,
        width: newWidth,
        height: newHeight,
        maintainAspect: true,
      );
      return Uint8List.fromList(img.encodePng(resized));
    }

    // Se a imagem for muito grande, reduz mantendo qualidade
    if (image.width > maxWidth || image.height > maxHeight) {
      final resized = img.copyResize(
        image,
        width: maxWidth,
        height: maxHeight,
        maintainAspect: true,
      );
      return Uint8List.fromList(img.encodePng(resized));
    }

    return imageBytes;
  }
}

