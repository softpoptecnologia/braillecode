import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/generator/domain/repositories/code_repository.dart';
import 'package:brillecode/features/generator/domain/usecases/generate_python_code_usecase.dart';
import 'package:dartz/dartz.dart';

class MockCodeRepository implements CodeRepository {
  @override
  Future<Either<Failure, String>> generatePythonCode(List<ASTNode> ast) async {
    if (ast.isEmpty) {
      return Left(CodeGenerationFailure('AST vazio'));
    }

    return Right('A = N\nB = N\nC = A + B');
  }
}

void main() {
  group('GeneratePythonCodeUseCase', () {
    test('deve gerar código Python quando bem-sucedido', () async {
      final repository = MockCodeRepository();
      final useCase = GeneratePythonCodeUseCase(repository);
      final ast = [
        const AssignmentNode(
          variable: 'A',
          expression: VariableNode(name: 'N'),
        ),
      ];

      final result = await useCase(ast);

      expect(result.isRight(), true);
      result.fold(
        (failure) => fail('Não deveria retornar erro'),
        (code) {
          expect(code, isNotEmpty);
          expect(code.contains('A = N'), true);
        },
      );
    });

    test('deve retornar erro quando AST está vazio', () async {
      final repository = MockCodeRepository();
      final useCase = GeneratePythonCodeUseCase(repository);

      final result = await useCase([]);

      expect(result.isLeft(), true);
      result.fold(
        (failure) => expect(failure, isA<CodeGenerationFailure>()),
        (code) => fail('Não deveria retornar sucesso'),
      );
    });
  });
}



