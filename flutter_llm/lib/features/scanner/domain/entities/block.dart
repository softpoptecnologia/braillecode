import 'package:equatable/equatable.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/entities/block_parameter.dart';

class Block extends Equatable {
  const Block({
    required this.id,
    required this.type,
    required this.position,
    this.parameters = const [],
    this.children = const [],
  });

  final String id;
  final BlockType type;
  final Position position;
  final List<BlockParameter> parameters;
  final List<Block> children;

  Block copyWith({
    String? id,
    BlockType? type,
    Position? position,
    List<BlockParameter>? parameters,
    List<Block>? children,
  }) {
    return Block(
      id: id ?? this.id,
      type: type ?? this.type,
      position: position ?? this.position,
      parameters: parameters ?? this.parameters,
      children: children ?? this.children,
    );
  }

  /// Texto legível do que foi identificado na peça (para a tela e explicação).
  /// Ex.: `A = 5`, `A = B`, `C = A + B`, `B > A`, `print(C)`.
  String get identifiedExpression {
    switch (type) {
      case BlockType.start:
        return 'início';
      case BlockType.elseBlock:
        return 'senão (else)';
      case BlockType.end:
        return 'fim';
      case BlockType.conditional:
        return 'se (if)';
      case BlockType.assignment:
        if (parameters.isEmpty) return 'atribuição';
        if (parameters.length >= 3) {
          final op = parameters[2].operator ?? '+';
          return '${parameters[0].name} = ${parameters[1].name} $op ${parameters[2].name}';
        }
        if (parameters.length >= 2) {
          return '${parameters[0].name} = ${parameters[1].name}';
        }
        return parameters[0].name;
      case BlockType.condition:
        if (parameters.length >= 2) {
          final op = parameters[1].operator ?? '>';
          return '${parameters[0].name} $op ${parameters[1].name}';
        }
        return 'condição';
      case BlockType.output:
        if (parameters.isEmpty) return 'saída';
        return 'print(${parameters[0].name})';
    }
  }

  @override
  List<Object?> get props => [id, type, position, parameters, children];
}

class Position extends Equatable {
  const Position({
    required this.x,
    required this.y,
    required this.width,
    required this.height,
  });

  final double x;
  final double y;
  final double width;
  final double height;

  double get centerY => y + height / 2;
  double get centerX => x + width / 2;

  @override
  List<Object?> get props => [x, y, width, height];
}



