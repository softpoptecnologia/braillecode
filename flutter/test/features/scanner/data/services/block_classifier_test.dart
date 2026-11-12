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

    test('deve separar if e condição na mesma linha', () {
      final blocks = classifier.classifyLine(
        recognizedText: 'if B > A',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'if1',
      );
      expect(blocks.length, 2);
      expect(blocks[0].type, BlockType.conditional);
      expect(blocks[1].type, BlockType.condition);
      expect(blocks[1].identifiedExpression, 'B > A');
    });

    test('deve classificar A = B e Saida C como nas peças', () {
      expect(
        classifier
            .classifyBlock(
              recognizedText: '(A) = (B)',
              position: const Position(x: 0, y: 0, width: 10, height: 10),
              id: '1',
            )
            ?.identifiedExpression,
        'A = B',
      );
      expect(
        classifier
            .classifyBlock(
              recognizedText: 'Saída C',
              position: const Position(x: 0, y: 0, width: 10, height: 10),
              id: '2',
            )
            ?.identifiedExpression,
        'print(C)',
      );
    });

    test('deve identificar A = 5 e B = 5 na expressão', () {
      final a5 = classifier.classifyBlock(
        recognizedText: 'A = 5',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'a5',
      );
      expect(a5?.type, BlockType.assignment);
      expect(a5?.identifiedExpression, 'A = 5');

      final b5 = classifier.classifyBlock(
        recognizedText: 'B = 5',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'b5',
      );
      expect(b5?.identifiedExpression, 'B = 5');

      final ab = classifier.classifyBlock(
        recognizedText: 'A = B',
        position: const Position(x: 0, y: 0, width: 100, height: 50),
        id: 'ab',
      );
      expect(ab?.identifiedExpression, 'A = B');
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

