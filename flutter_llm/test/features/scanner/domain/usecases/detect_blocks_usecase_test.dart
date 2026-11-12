import 'dart:typed_data';
import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/repositories/block_repository.dart';
import 'package:brillecode/features/scanner/domain/usecases/detect_blocks_usecase.dart';
import 'package:dartz/dartz.dart';

class MockBlockRepository implements BlockRepository {
  @override
  Future<Either<Failure, List<Block>>> detectBlocks(Uint8List imageBytes) async {
    // Mock implementation
    return Right([
      Block(
        id: 'block_1',
        type: BlockType.start,
        position: const Position(x: 0, y: 0, width: 100, height: 50),
      ),
    ]);
  }
}

void main() {
  group('DetectBlocksUseCase', () {
    test('deve retornar lista de blocos quando bem-sucedido', () async {
      final repository = MockBlockRepository();
      final useCase = DetectBlocksUseCase(repository);
      final imageBytes = Uint8List.fromList([1, 2, 3]);

      final result = await useCase(imageBytes);

      expect(result.isRight(), true);
      result.fold(
        (failure) => fail('Não deveria retornar erro'),
        (blocks) {
          expect(blocks.length, 1);
          expect(blocks[0].type, BlockType.start);
        },
      );
    });
  });
}



