enum BlockType {
  start,
  assignment,
  conditional,
  condition,
  output,
  elseBlock,
  end,
}

extension BlockTypeExtension on BlockType {
  String get label {
    switch (this) {
      case BlockType.start:
        return 'Início';
      case BlockType.assignment:
        return 'Atribuição';
      case BlockType.conditional:
        return 'Se (if)';
      case BlockType.condition:
        return 'Condição';
      case BlockType.output:
        return 'Saída';
      case BlockType.elseBlock:
        return 'Senão (else)';
      case BlockType.end:
        return 'Fim';
    }
  }
}



