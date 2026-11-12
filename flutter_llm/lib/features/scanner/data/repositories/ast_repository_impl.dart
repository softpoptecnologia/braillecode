import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/repositories/ast_repository.dart';
import 'package:dartz/dartz.dart';

class ASTRepositoryImpl implements ASTRepository {
  @override
  Future<Either<Failure, List<ASTNode>>> parseBlocksToAST(List<Block> blocks) async {
    try {
      print('\n═══════════════════════════════════════════════════════');
      print('🌳 CONVERTENDO BLOCOS PARA AST');
      print('═══════════════════════════════════════════════════════\n');
      print('📋 Blocos recebidos: ${blocks.length}');
      
      if (blocks.isEmpty) {
        print('❌ Nenhum bloco encontrado');
        return Left(ParsingFailure('Nenhum bloco encontrado'));
      }

      print('\n📦 Lista de blocos:');
      for (int i = 0; i < blocks.length; i++) {
        final block = blocks[i];
        print('   ${i + 1}. ${block.type.name.toUpperCase()}');
        if (block.parameters.isNotEmpty) {
          final params = block.parameters.map((p) => p.name).join(', ');
          print('      └─ Parâmetros: $params');
        }
      }
      print('');

      final astNodes = <ASTNode>[];
      int i = 0;

      while (i < blocks.length) {
        final block = blocks[i];
        print('   🔍 Processando bloco ${i + 1}/${blocks.length}: ${block.type.name}');

        switch (block.type) {
          case BlockType.start:
            print('      ✅ Adicionando START node');
            astNodes.add(const StartNode());
            i++;
            break;

          case BlockType.assignment:
            final assignmentNode = _parseAssignment(block);
            if (assignmentNode != null) {
              print('      ✅ Adicionando ASSIGNMENT node: ${assignmentNode.variable} = ...');
              astNodes.add(assignmentNode);
            } else {
              print('      ⚠️  ASSIGNMENT não pôde ser parseado (parâmetros inválidos)');
            }
            i++;
            break;

          case BlockType.conditional:
            print('      🔍 Tentando parsear CONDITIONAL (IF)...');
            final conditionalResult = _parseConditional(blocks, i);
            if (conditionalResult != null) {
              print('      ✅ Adicionando CONDITIONAL node');
              astNodes.add(conditionalResult.node);
              i = conditionalResult.nextIndex;
            } else {
              print('      ⚠️  CONDITIONAL não pôde ser parseado (estrutura incompleta)');
              i++;
            }
            break;

          case BlockType.output:
            final printNode = _parseOutput(block);
            if (printNode != null) {
              print('      ✅ Adicionando PRINT node: print(${printNode.value})');
              astNodes.add(printNode);
            } else {
              print('      ⚠️  OUTPUT não pôde ser parseado (sem parâmetros)');
            }
            i++;
            break;

          case BlockType.elseBlock:
            print('      ⚠️  ELSE isolado encontrado (sem IF antes)');
            print('      💡 ELSE precisa vir após um IF. Ignorando...');
            i++;
            break;

          case BlockType.condition:
            print('      ⚠️  CONDITION isolada encontrada (sem IF antes)');
            print('      💡 CONDITION precisa vir após um IF. Ignorando...');
            i++;
            break;

          default:
            print('      ⚠️  Tipo desconhecido: ${block.type.name}');
            i++;
            break;
        }
      }

      print('\n📊 RESULTADO DA CONVERSÃO:');
      print('   └─ ${astNodes.length} nó(s) AST criado(s)');
      
      if (astNodes.isEmpty) {
        print('\n⚠️  NENHUM NÓ AST FOI GERADO!');
        print('💡 Possíveis causas:');
        print('   • Blocos isolados (ELSE sem IF, CONDITION sem IF)');
        print('   • Blocos com parâmetros inválidos');
        print('   • Estrutura incompleta');
      } else {
        print('\n✅ Nós AST gerados:');
        for (int i = 0; i < astNodes.length; i++) {
          print('   ${i + 1}. ${astNodes[i].runtimeType}');
        }
      }
      print('');

      return Right(astNodes);
    } catch (e, stackTrace) {
      print('\n❌ ERRO ao parsear blocos: $e');
      print('Stack trace: $stackTrace\n');
      return Left(ParsingFailure('Erro ao parsear blocos: ${e.toString()}'));
    }
  }

  AssignmentNode? _parseAssignment(Block block) {
    if (block.parameters.isEmpty) return null;

    final variable = block.parameters[0].name;
    ExpressionNode expression;

    // Verifica se é uma operação binária (C = A + B)
    if (block.parameters.length >= 3) {
      final left = _toExpression(block.parameters[1].name);
      final operator = block.parameters[2].operator ?? '+';
      final right = _toExpression(block.parameters[2].name);

      expression = BinaryOperationNode(
        left: left,
        operator: operator,
        right: right,
      );
    } else if (block.parameters.length >= 2) {
      // Atribuição simples: A = N
      final value = block.parameters[1].name;
      if (_isNumeric(value)) {
        expression = NumberNode(value: value);
      } else {
        expression = VariableNode(name: value);
      }
    } else {
      return null;
    }

    return AssignmentNode(
      variable: variable,
      expression: expression,
    );
  }

  ConditionalParseResult? _parseConditional(List<Block> blocks, int startIndex) {
    if (startIndex + 1 >= blocks.length) return null;

    // Procura o bloco de condição após o IF
    int conditionIndex = startIndex + 1;
    while (conditionIndex < blocks.length && blocks[conditionIndex].type != BlockType.condition) {
      conditionIndex++;
    }

    if (conditionIndex >= blocks.length) return null;

    final conditionBlock = blocks[conditionIndex];
    if (conditionBlock.parameters.length < 2) return null;

    final left = VariableNode(name: conditionBlock.parameters[0].name);
    final operator = conditionBlock.parameters[1].operator ?? '>';
    final rightRaw = conditionBlock.parameters[1].name;
    final ExpressionNode right = _isNumeric(rightRaw)
        ? NumberNode(value: rightRaw)
        : VariableNode(name: rightRaw);

    final condition = ConditionNode(
      left: left,
      operator: operator,
      right: right,
    );

    // Procura blocos dentro do IF (true branch)
    final trueBranch = <ASTNode>[];
    int nextIndex = conditionIndex + 1;

    while (nextIndex < blocks.length) {
      final block = blocks[nextIndex];

      if (block.type == BlockType.elseBlock) {
        break;
      }

      if (block.type == BlockType.output) {
        final printNode = _parseOutput(block);
        if (printNode != null) {
          trueBranch.add(printNode);
        }
      } else if (block.type == BlockType.assignment) {
        final assignmentNode = _parseAssignment(block);
        if (assignmentNode != null) {
          trueBranch.add(assignmentNode);
        }
      }

      nextIndex++;
    }

    // Procura blocos dentro do ELSE (false branch)
    List<ASTNode>? falseBranch;
    if (nextIndex < blocks.length && blocks[nextIndex].type == BlockType.elseBlock) {
      falseBranch = <ASTNode>[];
      nextIndex++;

      while (nextIndex < blocks.length) {
        final block = blocks[nextIndex];

        if (block.type == BlockType.output) {
          final printNode = _parseOutput(block);
          if (printNode != null) {
            falseBranch.add(printNode);
          }
        } else if (block.type == BlockType.assignment) {
          final assignmentNode = _parseAssignment(block);
          if (assignmentNode != null) {
            falseBranch.add(assignmentNode);
          }
        }

        nextIndex++;
      }
    }

    return ConditionalParseResult(
      node: ConditionalNode(
        condition: condition,
        trueBranch: trueBranch,
        falseBranch: falseBranch,
      ),
      nextIndex: nextIndex,
    );
  }

  PrintNode? _parseOutput(Block block) {
    if (block.parameters.isEmpty) return null;

    final variable = block.parameters[0].name;
    return PrintNode(value: variable);
  }

  ExpressionNode _toExpression(String value) {
    if (_isNumeric(value)) return NumberNode(value: value);
    return VariableNode(name: value);
  }

  bool _isNumeric(String str) {
    return RegExp(r'^-?\d+$').hasMatch(str);
  }
}

class ConditionalParseResult {
  ConditionalParseResult({
    required this.node,
    required this.nextIndex,
  });

  final ConditionalNode node;
  final int nextIndex;
}

