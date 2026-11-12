import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/data/services/block_classifier.dart';

void main() {
  group('BlockClassifier', () {
    final classifier = BlockClassifier();

    test('deve classificar bloco START', () {
      final block = classifier.classifyBlock(
        recognizedText: 'start',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'block_1',
      );

      expect(block, isNotNull);
      expect(block?.type, BlockType.start);
    });

    test('deve classificar atribuição simples', () {
      final block = classifier.classifyBlock(
        recognizedText: 'A = N',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'block_1',
      );

      expect(block, isNotNull);
      expect(block?.type, BlockType.assignment);
      expect(block?.parameters.length, greaterThan(0));
    });

    test('deve classificar atribuição com operação binária', () {
      final block = classifier.classifyBlock(
        recognizedText: 'C = A + B',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'block_1',
      );

      expect(block, isNotNull);
      expect(block?.type, BlockType.assignment);
      expect(block?.parameters.length, greaterThanOrEqualTo(3));
    });

    test('deve classificar bloco IF', () {
      final block = classifier.classifyBlock(
        recognizedText: 'if',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'block_1',
      );

      expect(block, isNotNull);
      expect(block?.type, BlockType.conditional);
    });

    test('deve classificar condição', () {
      final block = classifier.classifyBlock(
        recognizedText: 'C > N',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'block_1',
      );

      expect(block, isNotNull);
      expect(block?.type, BlockType.condition);
    });

    test('deve classificar bloco ELSE', () {
      final block = classifier.classifyBlock(
        recognizedText: 'else',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'block_1',
      );

      expect(block, isNotNull);
      expect(block?.type, BlockType.elseBlock);
    });

    test('deve classificar saída', () {
      final block = classifier.classifyBlock(
        recognizedText: 'Saida A',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'block_1',
      );

      expect(block, isNotNull);
      expect(block?.type, BlockType.output);
    });
  });
}

