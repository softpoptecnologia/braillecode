import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/generator/domain/repositories/code_repository.dart';
import 'package:dartz/dartz.dart';

class CodeRepositoryImpl implements CodeRepository {
  @override
  Future<Either<Failure, String>> generatePythonCode(List<ASTNode> ast) async {
    try {
      print('\n═══════════════════════════════════════════════════════');
      print('🐍 PASSO 3: GERANDO CÓDIGO PYTHON');
      print('═══════════════════════════════════════════════════════\n');
      print('📋 AST recebido: ${ast.length} nó(s)');
      print('⏳ Convertendo AST para código Python...\n');
      
      final codeBuffer = StringBuffer();
      codeBuffer.writeln('# Código Python gerado automaticamente');
      codeBuffer.writeln('# Reconhecido a partir de blocos físicos');
      codeBuffer.writeln();
      const indentLevel = 0;

      for (int i = 0; i < ast.length; i++) {
        final node = ast[i];
        print('   ${i + 1}. Processando nó: ${node.runtimeType}');
        _generateNodeCode(node, codeBuffer, indentLevel);
      }

      final generatedCode = codeBuffer.toString().trimRight();
      
      print('\n📝 CÓDIGO PYTHON GERADO:');
      print('─' * 55);
      final lines = generatedCode.split('\n');
      for (int i = 0; i < lines.length; i++) {
        print('   ${i + 1}. ${lines[i]}');
      }
      print('─' * 55);
      print('\n✅ PASSO 3 CONCLUÍDO\n');
      
      return Right(generatedCode);
    } catch (e) {
      print('\n❌ ERRO AO GERAR CÓDIGO: $e\n');
      return Left(CodeGenerationFailure('Erro ao gerar código: ${e.toString()}'));
    }
  }

  void _generateNodeCode(ASTNode node, StringBuffer buffer, int indentLevel) {
    // 4 espaços — mesmo padrão do Photo-Text-Recognizer
    final indent = '    ' * indentLevel;

    switch (node) {
      case StartNode():
        // Start não gera código, apenas marca o início
        print('      └─ START: Nó inicial (não gera código)');
        break;

      case AssignmentNode(:final variable, :final expression):
        final exprCode = _generateExpressionCode(expression);
        final code = '$indent$variable = $exprCode';
        buffer.writeln(code);
        print('      └─ ASSIGNMENT: $variable = $exprCode');

      case ConditionalNode(:final condition, :final trueBranch, :final falseBranch):
        final conditionCode = _generateConditionCode(condition);
        final ifCode = '${indent}if $conditionCode:';
        buffer.writeln(ifCode);
        print('      └─ CONDITIONAL: if $conditionCode');
        print('         └─ Blocos no if: ${trueBranch.length}');

        // True branch
        for (final trueNode in trueBranch) {
          _generateNodeCode(trueNode, buffer, indentLevel + 1);
        }

        // False branch
        if (falseBranch != null && falseBranch.isNotEmpty) {
          buffer.writeln('${indent}else:');
          print('      └─ ELSE: Blocos no else: ${falseBranch.length}');
          for (final falseNode in falseBranch) {
            _generateNodeCode(falseNode, buffer, indentLevel + 1);
          }
        }

      case PrintNode(:final value):
        final code = '${indent}print($value)';
        buffer.writeln(code);
        print('      └─ PRINT: print($value)');

      default:
        print('      └─ Tipo desconhecido: ${node.runtimeType}');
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

