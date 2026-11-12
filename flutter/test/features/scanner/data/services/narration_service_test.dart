import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/features/scanner/data/services/narration_service.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/entities/block_parameter.dart';

void main() {
  final narration = NarrationService();

  test('roteiro inclui blocos identificados e código', () {
    final blocks = [
      Block(
        id: '1',
        type: BlockType.assignment,
        position: const Position(x: 0, y: 0, width: 10, height: 10),
        parameters: const [
          BlockParameter(name: 'B'),
          BlockParameter(name: '5'),
        ],
      ),
      Block(
        id: '2',
        type: BlockType.assignment,
        position: const Position(x: 0, y: 20, width: 10, height: 10),
        parameters: const [
          BlockParameter(name: 'A'),
          BlockParameter(name: 'B'),
        ],
      ),
    ];

    final script = narration.buildScript(
      blocks: blocks,
      pythonCode: 'B = 5\nA = B',
    );

    expect(script.toLowerCase(), contains('detectados 2 blocos'));
    expect(script.toLowerCase(), contains('igual a'));
    expect(script.toLowerCase(), contains('código python'));
  });

  test('roteiro vazio avisa que não reconheceu', () {
    final script = narration.buildScript(blocks: const []);
    expect(script.toLowerCase(), contains('nenhum bloco'));
  });
}
