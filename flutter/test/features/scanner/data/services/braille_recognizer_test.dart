import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/features/scanner/data/services/braille_cell_codec.dart';
import 'package:brillecode/features/scanner/data/services/braille_recognizer.dart';
import 'package:brillecode/features/scanner/data/services/block_classifier.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';

void main() {
  group('BrailleCellCodec', () {
    test('A = pontos 1 → ⠁', () {
      expect(BrailleCellCodec.fromDots([(0, 0)]), '⠁');
      expect(BrailleCellCodec.brailleToLetter['⠁'], 'A');
    });

    test('B = pontos 1+2 → ⠃', () {
      expect(BrailleCellCodec.fromDots([(0, 0), (1, 0)]), '⠃');
    });

    test('máscara round-trip', () {
      for (final letter in ['A', 'B', 'C', 'N', 'I', 'F']) {
        final braille = BrailleCellCodec.letterToBraille[letter]!;
        expect(BrailleCellCodec.brailleToLetter[braille], letter);
      }
    });
  });

  group('BrailleRecognizer', () {
    final recognizer = BrailleRecognizer();

    test('converte if e else', () {
      expect(recognizer.convertBrailleToText('⠊⠋'), 'if');
      expect(recognizer.convertBrailleToText('⠑⠇⠎⠑'), 'else');
    });

    test('converte A = N composto', () {
      // A ⠶ N
      final text = recognizer.convertBrailleToText('⠁⠶⠝');
      expect(text, isNotNull);
      expect(text!.toLowerCase().replaceAll(' ', ''), contains('a=n'));
    });

    test('fluxo Braille → classificador', () {
      final classifier = BlockClassifier();
      final cases = <String, BlockType>{
        '⠊⠋': BlockType.conditional,
        '⠑⠇⠎⠑': BlockType.elseBlock,
        '⠎⠞⠁⠗⠞': BlockType.start,
      };

      for (final entry in cases.entries) {
        final text = recognizer.convertBrailleToText(entry.key)!;
        final block = classifier.classifyBlock(
          recognizedText: text,
          position: const Position(x: 0, y: 0, width: 10, height: 10),
          id: entry.key,
        );
        expect(block?.type, entry.value, reason: entry.key);
      }
    });

    test('A = N Braille vira ASSIGNMENT', () {
      final text = recognizer.convertBrailleToText('⠁⠶⠝')!;
      final block = BlockClassifier().classifyBlock(
        recognizedText: text,
        position: const Position(x: 0, y: 0, width: 10, height: 10),
        id: '1',
      );
      expect(block?.type, BlockType.assignment);
    });
  });
}
