import 'dart:math' as math;
import 'dart:typed_data';
import 'package:image/image.dart' as img;
import 'package:brillecode/features/scanner/data/services/braille_cell_codec.dart';
import 'package:brillecode/features/scanner/data/services/ocr_text_span.dart';

/// Ponto candidato (centro + raio aproximado em px).
class BrailleDot {
  const BrailleDot({required this.x, required this.y, required this.radius});
  final double x;
  final double y;
  final double radius;
}

/// Célula 2×3 decodificada.
class BrailleCell {
  const BrailleCell({
    required this.char,
    required this.cx,
    required this.cy,
    required this.dotCount,
  });
  final String char;
  final double cx;
  final double cy;
  final int dotCount;
}

/// Detector de Braille em foto (relevo → blobs → células → Unicode).
///
/// ## Design do algoritmo
/// 1. **Pré-processar**: cinza, contraste, top-hat/black-hat aproximado
///    para realçar pontos em relevo (sombra/brilho).
/// 2. **Blobs**: componentes conexos escuros/claros com área e circularidade
///    típicas de ponto Braille.
/// 3. **Passo**: mediana da distância ao vizinho mais próximo ≈ pitch da célula.
/// 4. **Agrupar**: BFS de pontos numa janela ~2.4×pitch → até 6 pontos/célula.
/// 5. **Grade 2×3**: normaliza posições → máscara → Unicode U+2800+mask.
/// 6. **Linhas**: células com Y próximo formam uma linha de leitura L→R.
///
/// Limitações: iluminação rasante ajuda; tinta manuscrita e textura da
/// madeira geram falsos positivos — o [VisionService] usa isto como
/// *fallback* quando o OCR alfabético falha.
class BrailleDotDetector {
  /// Detecta linhas de texto Braille na imagem.
  List<OcrTextSpan> detectLines(Uint8List imageBytes) {
    final decoded = img.decodeImage(imageBytes);
    if (decoded == null) {
      print('BrailleDotDetector: não decodificou imagem');
      return [];
    }

    var image = decoded;
    final maxSide = math.max(image.width, image.height);
    if (maxSide > 1200) {
      final scale = 1200 / maxSide;
      image = img.copyResize(
        image,
        width: (image.width * scale).round(),
        height: (image.height * scale).round(),
        maintainAspect: true,
      );
    }

    final gray = img.grayscale(image);
    final dots = _detectDots(gray);
    print('BrailleDotDetector: ${dots.length} ponto(s) candidato(s)');
    if (dots.isEmpty) return [];

    final pitch = _medianNearestNeighbor(dots);
    print('BrailleDotDetector: pitch≈${pitch.toStringAsFixed(1)}px');

    final cells = _clusterCells(dots, pitch);
    print('BrailleDotDetector: ${cells.length} célula(s)');
    if (cells.isEmpty) return [];

    return _cellsToLines(cells, pitch);
  }

  /// Também devolve as células cruas (útil para debug/testes).
  List<BrailleCell> detectCells(Uint8List imageBytes) {
    final decoded = img.decodeImage(imageBytes);
    if (decoded == null) return [];
    var image = decoded;
    final maxSide = math.max(image.width, image.height);
    if (maxSide > 1200) {
      final scale = 1200 / maxSide;
      image = img.copyResize(
        image,
        width: (image.width * scale).round(),
        height: (image.height * scale).round(),
        maintainAspect: true,
      );
    }
    final gray = img.grayscale(image);
    final dots = _detectDots(gray);
    if (dots.isEmpty) return [];
    final pitch = _medianNearestNeighbor(dots);
    return _clusterCells(dots, pitch);
  }

  List<BrailleDot> _detectDots(img.Image gray) {
    final enhanced = _enhanceRelief(gray);
    final fromDark = _blobsFromBinary(_threshold(enhanced, dark: true));
    final fromLight = _blobsFromBinary(_threshold(enhanced, dark: false));

    final all = <BrailleDot>[...fromDark, ...fromLight];
    // Dedup
    final unique = <BrailleDot>[];
    for (final d in all) {
      final dup = unique.any((u) {
        final dist = math.sqrt(
          (d.x - u.x) * (d.x - u.x) + (d.y - u.y) * (d.y - u.y),
        );
        return dist < math.max(d.radius, u.radius) * 1.6;
      });
      if (!dup) unique.add(d);
    }

    // Filtra por tamanho típico de ponto (relativo à imagem)
    final minR = math.max(1.5, gray.width * 0.002);
    final maxR = math.max(8.0, gray.width * 0.025);
    return unique
        .where((d) => d.radius >= minR && d.radius <= maxR)
        .toList();
  }

  /// Realce simples de relevo (aproximação top-hat / black-hat).
  img.Image _enhanceRelief(img.Image gray) {
    final blurred = img.gaussianBlur(gray, radius: 3);
    final out = img.Image(width: gray.width, height: gray.height);
    for (var y = 0; y < gray.height; y++) {
      for (var x = 0; x < gray.width; x++) {
        final g = img.getLuminance(gray.getPixel(x, y));
        final b = img.getLuminance(blurred.getPixel(x, y));
        // |local - blur| realça tanto brilho quanto sombra do ponto
        final v = ((g - b).abs() * 2.2).clamp(0.0, 1.0);
        final c = (v * 255).round().clamp(0, 255);
        out.setPixelRgb(x, y, c, c, c);
      }
    }
    return out;
  }

  img.Image _threshold(img.Image enhanced, {required bool dark}) {
    final samples = <int>[];
    final step = math.max(1, (enhanced.width * enhanced.height / 20000).round());
    var i = 0;
    for (var y = 0; y < enhanced.height; y++) {
      for (var x = 0; x < enhanced.width; x++) {
        if ((i++ % step) != 0) continue;
        samples.add(
          (img.getLuminance(enhanced.getPixel(x, y)) * 255).round(),
        );
      }
    }
    samples.sort();
    // Percentil alto: só picos fortes de relevo (menos ruído de textura)
    final thr = samples.isEmpty
        ? 160
        : samples[(samples.length * 0.92).floor().clamp(0, samples.length - 1)];

    final out = img.Image(width: enhanced.width, height: enhanced.height);
    for (var y = 0; y < enhanced.height; y++) {
      for (var x = 0; x < enhanced.width; x++) {
        final v =
            (img.getLuminance(enhanced.getPixel(x, y)) * 255).round();
        // dark=true: picos do realce; dark=false: usa limiar um pouco mais baixo
        final localThr = dark ? thr : (thr * 0.85).round();
        final c = v >= localThr ? 255 : 0;
        out.setPixelRgb(x, y, c, c, c);
      }
    }
    return out;
  }

  List<BrailleDot> _blobsFromBinary(img.Image binary) {
    final w = binary.width;
    final h = binary.height;
    final visited = List<bool>.filled(w * h, false);
    final dots = <BrailleDot>[];

    bool on(int x, int y) =>
        img.getLuminance(binary.getPixel(x, y)) > 0.5;

    for (var y = 0; y < h; y++) {
      for (var x = 0; x < w; x++) {
        final idx = y * w + x;
        if (visited[idx] || !on(x, y)) continue;

        var minX = x, maxX = x, minY = y, maxY = y;
        var sumX = 0.0, sumY = 0.0, count = 0;
        final stack = <(int, int)>[(x, y)];
        visited[idx] = true;

        while (stack.isNotEmpty) {
          final (cx, cy) = stack.removeLast();
          sumX += cx;
          sumY += cy;
          count++;
          if (cx < minX) minX = cx;
          if (cx > maxX) maxX = cx;
          if (cy < minY) minY = cy;
          if (cy > maxY) maxY = cy;

          for (var dy = -1; dy <= 1; dy++) {
            for (var dx = -1; dx <= 1; dx++) {
              if (dx == 0 && dy == 0) continue;
              final nx = cx + dx;
              final ny = cy + dy;
              if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
              final nidx = ny * w + nx;
              if (visited[nidx] || !on(nx, ny)) continue;
              visited[nidx] = true;
              stack.add((nx, ny));
            }
          }
        }

        if (count < 6 || count > 220) continue;
        final bw = maxX - minX + 1;
        final bh = maxY - minY + 1;
        final aspect = bw / bh;
        if (aspect < 0.55 || aspect > 1.8) continue;
        final fill = count / (bw * bh);
        if (fill < 0.45) continue;

        dots.add(
          BrailleDot(
            x: sumX / count,
            y: sumY / count,
            radius: math.sqrt(count / math.pi),
          ),
        );
      }
    }
    return dots;
  }

  double _medianNearestNeighbor(List<BrailleDot> dots) {
    if (dots.length < 2) return 16.0;
    final dists = <double>[];
    for (var i = 0; i < dots.length; i++) {
      var best = double.infinity;
      for (var j = 0; j < dots.length; j++) {
        if (i == j) continue;
        final dx = dots[i].x - dots[j].x;
        final dy = dots[i].y - dots[j].y;
        final d = math.sqrt(dx * dx + dy * dy);
        if (d < best) best = d;
      }
      dists.add(best);
    }
    dists.sort();
    return dists[dists.length ~/ 2];
  }

  List<BrailleCell> _clusterCells(List<BrailleDot> dots, double pitch) {
    final unused = <int>{for (var i = 0; i < dots.length; i++) i};
    final cells = <BrailleCell>[];
    final cellRadius = pitch * 2.4;

    while (unused.isNotEmpty) {
      final seed = unused.reduce((a, b) {
        final da = dots[a];
        final db = dots[b];
        if (da.y != db.y) return da.y < db.y ? a : b;
        return da.x <= db.x ? a : b;
      });

      final group = <int>[];
      final queue = <int>[seed];
      unused.remove(seed);

      while (queue.isNotEmpty) {
        final i = queue.removeLast();
        group.add(i);
        final d = dots[i];
        for (final j in unused.toList()) {
          final o = dots[j];
          final dist = math.sqrt(
            (d.x - o.x) * (d.x - o.x) + (d.y - o.y) * (d.y - o.y),
          );
          if (dist <= cellRadius) {
            unused.remove(j);
            queue.add(j);
          }
        }
        if (group.length >= 6) break;
      }

      // Mantém os 6 mais próximos do canto superior-esquerdo
      final minX = group.map((i) => dots[i].x).reduce(math.min);
      final minY = group.map((i) => dots[i].y).reduce(math.min);
      group.sort((a, b) {
        final da =
            (dots[a].x - minX) * (dots[a].x - minX) +
            (dots[a].y - minY) * (dots[a].y - minY);
        final db =
            (dots[b].x - minX) * (dots[b].x - minX) +
            (dots[b].y - minY) * (dots[b].y - minY);
        return da.compareTo(db);
      });
      final cellDots = group.take(6).toList();

      final char = _decodeCell(dots, cellDots, pitch, minX, minY);
      final cx =
          cellDots.map((i) => dots[i].x).reduce((a, b) => a + b) /
          cellDots.length;
      final cy =
          cellDots.map((i) => dots[i].y).reduce((a, b) => a + b) /
          cellDots.length;

      cells.add(
        BrailleCell(
          char: char,
          cx: cx,
          cy: cy,
          dotCount: cellDots.length,
        ),
      );
    }

    cells.sort((a, b) {
      final dy = a.cy.compareTo(b.cy);
      if (dy != 0) return dy;
      return a.cx.compareTo(b.cx);
    });
    return cells;
  }

  String _decodeCell(
    List<BrailleDot> dots,
    List<int> indices,
    double pitch,
    double minX,
    double minY,
  ) {
    final occupied = <(int, int)>{};
    for (final i in indices) {
      final d = dots[i];
      final col = (d.x - minX) < pitch * 0.7 ? 0 : 1;
      final relY = (d.y - minY) / math.max(pitch * 2.2, 1e-3);
      final int row;
      if (relY < 0.45) {
        row = 0;
      } else if (relY < 1.15) {
        row = 1;
      } else {
        row = 2;
      }
      occupied.add((row, col));
    }
    return BrailleCellCodec.fromDots(occupied);
  }

  List<OcrTextSpan> _cellsToLines(List<BrailleCell> cells, double pitch) {
    if (cells.isEmpty) return [];

    final lines = <List<BrailleCell>>[];
    var current = <BrailleCell>[cells.first];
    var lastY = cells.first.cy;

    for (var i = 1; i < cells.length; i++) {
      final c = cells[i];
      if ((c.cy - lastY).abs() <= pitch * 2.5) {
        current.add(c);
        lastY = (lastY + c.cy) / 2;
      } else {
        current.sort((a, b) => a.cx.compareTo(b.cx));
        lines.add(current);
        current = [c];
        lastY = c.cy;
      }
    }
    current.sort((a, b) => a.cx.compareTo(b.cx));
    lines.add(current);

    return lines.map((lineCells) {
      final braille = lineCells.map((c) => c.char).join();
      final minX = lineCells.map((c) => c.cx).reduce(math.min);
      final minY = lineCells.map((c) => c.cy).reduce(math.min);
      final maxX = lineCells.map((c) => c.cx).reduce(math.max);
      final maxY = lineCells.map((c) => c.cy).reduce(math.max);
      return OcrTextSpan(
        text: braille,
        x: minX,
        y: minY,
        width: math.max(1, maxX - minX),
        height: math.max(1, maxY - minY),
      );
    }).toList();
  }
}
