import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/scanner/domain/repositories/ast_repository.dart';
import 'package:brillecode/features/scanner/domain/usecases/parse_blocks_to_ast_usecase.dart';
import 'package:dartz/dartz.dart';

class MockASTRepository implements ASTRepository {
  @override
  Future<Either<Failure, List<ASTNode>>> parseBlocksToAST(List<Block> blocks) async {
    if (blocks.isEmpty) {
      return Left(ParsingFailure('Nenhum bloco encontrado'));
    }

    return Right([
      const StartNode(),
      AssignmentNode(
        variable: 'A',
        expression: VariableNode(name: 'N'),
      ),
    ]);
  }
}

void main() {
  group('ParseBlocksToASTUseCase', () {
    test('deve retornar AST quando bem-sucedido', () async {
      final repository = MockASTRepository();
      final useCase = ParseBlocksToASTUseCase(repository);
      final blocks = [
        Block(
          id: 'block_1',
          type: BlockType.start,
          position: const Position(x: 0, y: 0, width: 100, height: 50),
        ),
      ];

      final result = await useCase(blocks);

      expect(result.isRight(), true);
      result.fold(
        (failure) => fail('Não deveria retornar erro'),
        (ast) {
          expect(ast.length, 2);
          expect(ast[0], isA<StartNode>());
          expect(ast[1], isA<AssignmentNode>());
        },
      );
    });

    test('deve retornar erro quando lista de blocos está vazia', () async {
      final repository = MockASTRepository();
      final useCase = ParseBlocksToASTUseCase(repository);

      final result = await useCase([]);

      expect(result.isLeft(), true);
      result.fold(
        (failure) => expect(failure, isA<ParsingFailure>()),
        (ast) => fail('Não deveria retornar sucesso'),
      );
    });
  });
}



