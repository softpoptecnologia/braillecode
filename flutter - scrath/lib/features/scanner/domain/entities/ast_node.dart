import 'package:equatable/equatable.dart';

abstract class ASTNode extends Equatable {
  const ASTNode();
}

class StartNode extends ASTNode {
  const StartNode();

  @override
  List<Object?> get props => [];
}

class AssignmentNode extends ASTNode {
  const AssignmentNode({
    required this.variable,
    required this.expression,
  });

  final String variable;
  final ExpressionNode expression;

  @override
  List<Object?> get props => [variable, expression];
}

class ConditionalNode extends ASTNode {
  const ConditionalNode({
    required this.condition,
    required this.trueBranch,
    this.falseBranch,
  });

  final ConditionNode condition;
  final List<ASTNode> trueBranch;
  final List<ASTNode>? falseBranch;

  @override
  List<Object?> get props => [condition, trueBranch, falseBranch];
}

class PrintNode extends ASTNode {
  const PrintNode({
    required this.value,
  });

  final String value;

  @override
  List<Object?> get props => [value];
}

abstract class ExpressionNode extends ASTNode {
  const ExpressionNode();
}

class VariableNode extends ExpressionNode {
  const VariableNode({
    required this.name,
  });

  final String name;

  @override
  List<Object?> get props => [name];
}

class NumberNode extends ExpressionNode {
  const NumberNode({
    required this.value,
  });

  final String value;

  @override
  List<Object?> get props => [value];
}

class BinaryOperationNode extends ExpressionNode {
  const BinaryOperationNode({
    required this.left,
    required this.operator,
    required this.right,
  });

  final ExpressionNode left;
  final String operator;
  final ExpressionNode right;

  @override
  List<Object?> get props => [left, operator, right];
}

class ConditionNode extends ASTNode {
  const ConditionNode({
    required this.left,
    required this.operator,
    required this.right,
  });

  final ExpressionNode left;
  final String operator;
  final ExpressionNode right;

  @override
  List<Object?> get props => [left, operator, right];
}



