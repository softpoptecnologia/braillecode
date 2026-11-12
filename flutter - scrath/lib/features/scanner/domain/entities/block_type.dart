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
        return 'start';
      case BlockType.assignment:
        return 'assignment';
      case BlockType.conditional:
        return 'if';
      case BlockType.condition:
        return 'condition';
      case BlockType.output:
        return 'saida';
      case BlockType.elseBlock:
        return 'else';
      case BlockType.end:
        return 'end';
    }
  }
}



