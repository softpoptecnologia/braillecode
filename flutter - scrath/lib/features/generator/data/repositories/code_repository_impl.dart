import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/generator/domain/repositories/code_repository.dart';
import 'package:dartz/dartz.dart';

class CodeRepositoryImpl implements CodeRepository {
  @override
  Future<Either<Failure, String>> generatePythonCode(List<ASTNode> ast) async {
    try {
      final codeBuffer = StringBuffer();
      int indentLevel = 0;

      for (final node in ast) {
        _generateNodeCode(node, codeBuffer, indentLevel);
      }

      return Right(codeBuffer.toString().trim());
    } catch (e) {
      return Left(CodeGenerationFailure('Erro ao gerar código: ${e.toString()}'));
    }
  }

  void _generateNodeCode(ASTNode node, StringBuffer buffer, int indentLevel) {
    final indent = '  ' * indentLevel;

    switch (node) {
      case StartNode():
        // Start não gera código, apenas marca o início
        break;

      case AssignmentNode(:final variable, :final expression):
        buffer.writeln('$indent$variable = ${_generateExpressionCode(expression)}');

      case ConditionalNode(:final condition, :final trueBranch, :final falseBranch):
        final conditionCode = _generateConditionCode(condition);
        buffer.writeln('${indent}if $conditionCode:');

        // True branch
        for (final trueNode in trueBranch) {
          _generateNodeCode(trueNode, buffer, indentLevel + 1);
        }

        // False branch
        if (falseBranch != null && falseBranch.isNotEmpty) {
          buffer.writeln('${indent}else:');
          for (final falseNode in falseBranch) {
            _generateNodeCode(falseNode, buffer, indentLevel + 1);
          }
        }

      case PrintNode(:final value):
        buffer.writeln('${indent}print($value)');

      default:
        break;
    }
  }

  String _generateExpressionCode(ExpressionNode expression) {
    switch (expression) {
      case VariableNode(:final name):
        return name;

      case NumberNode(:final value):
        return value;

      case BinaryOperationNode(:final left, :final operator, :final right):
        final leftCode = _generateExpressionCode(left);
        final rightCode = _generateExpressionCode(right);
        return '$leftCode $operator $rightCode';

      default:
        return '';
    }
  }

  String _generateConditionCode(ConditionNode condition) {
    final left = _generateExpressionCode(condition.left);
    final right = _generateExpressionCode(condition.right);
    return '$left ${condition.operator} $right';
  }
}

