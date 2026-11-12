import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/generator/data/repositories/code_repository_impl.dart';

void main() {
  group('CodeRepositoryImpl', () {
    final repository = CodeRepositoryImpl();

    test('deve gerar código Python para atribuição simples', () async {
      final ast = [
        const AssignmentNode(
          variable: 'A',
          expression: VariableNode(name: 'N'),
        ),
      ];

      final result = await repository.generatePythonCode(ast);

      expect(result.isRight(), true);
      result.fold(
        (failure) => fail('Não deveria retornar erro'),
        (code) {
          expect(code, contains('A = N'));
        },
      );
    });

    test('deve gerar código Python para operação binária', () async {
      final ast = [
        const AssignmentNode(
          variable: 'C',
          expression: BinaryOperationNode(
            left: VariableNode(name: 'A'),
            operator: '+',
            right: VariableNode(name: 'B'),
          ),
        ),
      ];

      final result = await repository.generatePythonCode(ast);

      expect(result.isRight(), true);
      result.fold(
        (failure) => fail('Não deveria retornar erro'),
        (code) {
          expect(code, contains('C = A + B'));
        },
      );
    });

    test('deve gerar código Python para condicional', () async {
      final ast = [
        const ConditionalNode(
          condition: ConditionNode(
            left: VariableNode(name: 'C'),
            operator: '>',
            right: VariableNode(name: 'N'),
          ),
          trueBranch: [
            PrintNode(value: 'A'),
          ],
          falseBranch: [
            PrintNode(value: 'B'),
          ],
        ),
      ];

      final result = await repository.generatePythonCode(ast);

      expect(result.isRight(), true);
      result.fold(
        (failure) => fail('Não deveria retornar erro'),
        (code) {
          expect(code, contains('if C > N:'));
          expect(code, contains('print(A)'));
          expect(code, contains('else:'));
          expect(code, contains('print(B)'));
        },
      );
    });
  });
}



