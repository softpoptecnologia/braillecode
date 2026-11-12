import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/features/scanner/data/services/ocr_text_span.dart';
import 'package:brillecode/features/scanner/data/services/block_classifier.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';

/// Simula o agrupamento Y usado no MLKitOCRService (mesma regra).
List<OcrTextSpan> groupWordsIntoLines(List<OcrTextSpan> words) {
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
      currentY =
          current.map((w) => w.y + w.height / 2).reduce((a, b) => a + b) /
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
    final maxRight =
        lineWords.map((w) => w.x + w.width).reduce((a, b) => a > b ? a : b);
    final maxBottom =
        lineWords.map((w) => w.y + w.height).reduce((a, b) => a > b ? a : b);
    return OcrTextSpan(
      text: text,
      x: minX,
      y: minY,
      width: maxRight - minX,
      height: maxBottom - minY,
    );
  }).toList();
}

void main() {
  test('agrupa tokens A = N na mesma linha', () {
    final words = [
      const OcrTextSpan(text: 'A', x: 10, y: 100, width: 20, height: 30),
      const OcrTextSpan(text: '=', x: 40, y: 102, width: 15, height: 28),
      const OcrTextSpan(text: 'N', x: 65, y: 98, width: 20, height: 32),
      const OcrTextSpan(text: 'start', x: 10, y: 20, width: 60, height: 30),
    ];

    final lines = groupWordsIntoLines(words);
    expect(lines.length, 2);
    expect(lines[0].text.toLowerCase(), 'start');
    expect(lines[1].text, 'A = N');

    final classifier = BlockClassifier();
    final block = classifier.classifyBlock(
      recognizedText: lines[1].text,
      position: const Position(x: 0, y: 0, width: 100, height: 50),
      id: '1',
    );
    expect(block?.type, BlockType.assignment);
  });

  test('fluxo tipico gera blocos classificados', () {
    final lines = [
      'start',
      'A = N',
      'B = N',
      'C = A + B',
      'if',
      'C > N',
      'Saida A',
      'else',
      'Saida B',
    ];
    final classifier = BlockClassifier();
    final types = lines
        .map(
          (t) => classifier
              .classifyBlock(
                recognizedText: t,
                position: const Position(x: 0, y: 0, width: 10, height: 10),
                id: t,
              )
              ?.type,
        )
        .toList();

    expect(types, [
      BlockType.start,
      BlockType.assignment,
      BlockType.assignment,
      BlockType.assignment,
      BlockType.conditional,
      BlockType.condition,
      BlockType.output,
      BlockType.elseBlock,
      BlockType.output,
    ]);
  });
}
