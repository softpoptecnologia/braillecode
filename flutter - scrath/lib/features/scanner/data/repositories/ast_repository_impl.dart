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
      if (blocks.isEmpty) {
        return Left(ParsingFailure('Nenhum bloco encontrado'));
      }

      final astNodes = <ASTNode>[];
      int i = 0;

      while (i < blocks.length) {
        final block = blocks[i];

        switch (block.type) {
          case BlockType.start:
            astNodes.add(const StartNode());
            i++;
            break;

          case BlockType.assignment:
            final assignmentNode = _parseAssignment(block);
            if (assignmentNode != null) {
              astNodes.add(assignmentNode);
            }
            i++;
            break;

          case BlockType.conditional:
            final conditionalResult = _parseConditional(blocks, i);
            if (conditionalResult != null) {
              astNodes.add(conditionalResult.node);
              i = conditionalResult.nextIndex;
            } else {
              i++;
            }
            break;

          case BlockType.output:
            final printNode = _parseOutput(block);
            if (printNode != null) {
              astNodes.add(printNode);
            }
            i++;
            break;

          default:
            i++;
            break;
        }
      }

      return Right(astNodes);
    } catch (e) {
      return Left(ParsingFailure('Erro ao parsear blocos: ${e.toString()}'));
    }
  }

  AssignmentNode? _parseAssignment(Block block) {
    if (block.parameters.isEmpty) return null;

    final variable = block.parameters[0].name;
    ExpressionNode expression;

    // Verifica se é uma operação binária (C = A + B)
    if (block.parameters.length >= 3) {
      final left = VariableNode(name: block.parameters[1].name);
      final operator = block.parameters[2].operator ?? '+';
      final right = VariableNode(name: block.parameters[2].name);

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
    final right = VariableNode(name: conditionBlock.parameters[1].name);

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

