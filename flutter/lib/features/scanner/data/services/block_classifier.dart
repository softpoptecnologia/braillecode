import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/entities/block_parameter.dart';
import 'package:brillecode/features/scanner/data/services/braille_recognizer.dart';

/// Classifica linhas de OCR em tipos de bloco EduBrailleCode.
class BlockClassifier {
  BlockClassifier({BrailleRecognizer? brailleRecognizer})
      : _brailleRecognizer = brailleRecognizer ?? BrailleRecognizer();

  final BrailleRecognizer _brailleRecognizer;

  /// Uma linha pode gerar vários blocos (ex.: `if B > A` → IF + CONDITION).
  List<Block> classifyLine({
    required String recognizedText,
    required Position position,
    required String id,
  }) {
    final single = classifyBlock(
      recognizedText: recognizedText,
      position: position,
      id: id,
    );
    if (single != null) {
      // Se era só IF mas a linha ainda tem condição, extrai também
      if (single.type == BlockType.conditional) {
        final condition = _tryParseCondition(
          _prepare(recognizedText).$1,
          position,
          '${id}_cond',
        );
        if (condition != null) {
          return [single, condition];
        }
      }
      return [single];
    }

    // Tenta IF + condição na mesma linha mesmo se classifyBlock falhou parcialmente
    final prepared = _prepare(recognizedText);
    final lower = prepared.$2;
    if (_containsKeyword(lower, ['if', 'se'])) {
      final blocks = <Block>[
        Block(id: id, type: BlockType.conditional, position: position),
      ];
      final condition = _tryParseCondition(prepared.$1, position, '${id}_cond');
      if (condition != null) blocks.add(condition);
      return blocks;
    }

    return const [];
  }

  Block? classifyBlock({
    required String recognizedText,
    required Position position,
    required String id,
  }) {
    print('\n   🔍 Analisando texto: "$recognizedText"');

    final prepared = _prepare(recognizedText);
    final text = prepared.$1;
    final lower = prepared.$2;
    print('   └─ Texto processado: "$text"');

    if (_containsKeyword(lower, ['start', 'inicio', 'início'])) {
      print('   ✅ CLASSIFICADO: START');
      return Block(id: id, type: BlockType.start, position: position);
    }

    // ELSE antes de IF
    if (_containsKeyword(lower, ['else', 'senao', 'senão', 'seno'])) {
      print('   ✅ CLASSIFICADO: ELSE');
      return Block(id: id, type: BlockType.elseBlock, position: position);
    }

    // IF sozinho (condição pode vir na mesma linha via classifyLine)
    if (_isOnlyKeyword(lower, ['if', 'se']) ||
        ( _containsKeyword(lower, ['if', 'se']) &&
            _tryParseCondition(text, position, id) == null &&
            !_looksLikeAssignment(text) &&
            !_looksLikeOutput(lower))) {
      print('   ✅ CLASSIFICADO: IF');
      return Block(id: id, type: BlockType.conditional, position: position);
    }

    // Operações binárias ANTES de atribuição simples
    final binaryAssignment = RegExp(
      r'([a-z][a-z0-9]*)\s*=\s*\(?\s*([a-z][a-z0-9]*|\d+)\s*([+\-*/])\s*([a-z][a-z0-9]*|\d+)\s*\)?',
      caseSensitive: false,
    ).firstMatch(text);
    if (binaryAssignment != null) {
      final variable = _normalizeName(binaryAssignment.group(1)!);
      final left = _normalizeName(binaryAssignment.group(2)!);
      final operator = binaryAssignment.group(3)!;
      final right = _normalizeName(binaryAssignment.group(4)!);
      if (_isValidVariableOrName(variable) &&
          _isValidVariableOrName(left) &&
          _isValidVariableOrName(right)) {
        print(
          '   ✅ CLASSIFICADO: ASSIGNMENT ($variable = $left $operator $right)',
        );
        return Block(
          id: id,
          type: BlockType.assignment,
          position: position,
          parameters: [
            BlockParameter(name: variable),
            BlockParameter(name: left),
            BlockParameter(name: right, operator: operator),
          ],
        );
      }
    }

    final simpleAssignment = RegExp(
      r'([a-z][a-z0-9]*)\s*=\s*([a-z][a-z0-9]*|\d+)',
      caseSensitive: false,
    ).firstMatch(text);
    if (simpleAssignment != null &&
        !RegExp(r'[><]').hasMatch(text) &&
        !_containsKeyword(lower, ['if', 'se'])) {
      final variable = _normalizeName(simpleAssignment.group(1)!);
      final expression = _normalizeName(simpleAssignment.group(2)!);
      if (_isValidVariableOrName(variable) &&
          _isValidVariableOrName(expression)) {
        print('   ✅ CLASSIFICADO: ASSIGNMENT ($variable = $expression)');
        return Block(
          id: id,
          type: BlockType.assignment,
          position: position,
          parameters: [
            BlockParameter(name: variable),
            BlockParameter(name: expression),
          ],
        );
      }
    }

    final messyAssignment = RegExp(
      r'([a-z0-9])\s*=\s*\(?\s*([a-z0-9]+)\s*\)?',
      caseSensitive: false,
    ).firstMatch(text);
    if (messyAssignment != null && !RegExp(r'[><]').hasMatch(text)) {
      final variable = _normalizeName(messyAssignment.group(1)!);
      final expression = _normalizeName(messyAssignment.group(2)!);
      print('   ✅ CLASSIFICADO: ASSIGNMENT ($variable = $expression) [OCR]');
      return Block(
        id: id,
        type: BlockType.assignment,
        position: position,
        parameters: [
          BlockParameter(name: variable),
          BlockParameter(name: expression),
        ],
      );
    }

    final condition = _tryParseCondition(text, position, id);
    if (condition != null && !_containsKeyword(lower, ['if', 'se'])) {
      return condition;
    }

    // Saída / print (com erros comuns de OCR)
    final outputMatch = RegExp(
      r'(saida|saída|salda|saiada|print|output|saioa)\s*[:\-]?\s*([a-z][a-z0-9]*)',
      caseSensitive: false,
    ).firstMatch(text);
    if (outputMatch != null) {
      final variable = _normalizeName(outputMatch.group(2)!);
      print('   ✅ CLASSIFICADO: OUTPUT ($variable)');
      return Block(
        id: id,
        type: BlockType.output,
        position: position,
        parameters: [BlockParameter(name: variable)],
      );
    }

    // Só a palavra Saída + letra solta depois no mesmo texto
    if (_containsKeyword(lower, ['saida', 'saída', 'print', 'output'])) {
      final letter = RegExp(r'\b([a-z])\b', caseSensitive: false).allMatches(text);
      // pega última letra isolada (variável)
      String? variable;
      for (final m in letter) {
        final v = m.group(1)!;
        if (!['i', 'f', 'e'].contains(v.toLowerCase())) {
          variable = _normalizeName(v);
        }
      }
      if (variable != null) {
        print('   ✅ CLASSIFICADO: OUTPUT ($variable) [heurística]');
        return Block(
          id: id,
          type: BlockType.output,
          position: position,
          parameters: [BlockParameter(name: variable)],
        );
      }
    }

    if (lower == 'ap' || lower.startsWith('ap ')) {
      print('   ✅ CLASSIFICADO: OUTPUT (A) [heurística AP]');
      return Block(
        id: id,
        type: BlockType.output,
        position: position,
        parameters: [BlockParameter(name: 'A')],
      );
    }

    // IF com condição na mesma linha (retorna só IF; classifyLine adiciona CONDITION)
    if (_containsKeyword(lower, ['if', 'se'])) {
      print('   ✅ CLASSIFICADO: IF (linha composta)');
      return Block(id: id, type: BlockType.conditional, position: position);
    }

    print('   ❌ NÃO CLASSIFICADO');
    return null;
  }

  (String, String) _prepare(String recognizedText) {
    var normalizedText = recognizedText;
    if (_brailleRecognizer.containsBraillePatterns(recognizedText)) {
      normalizedText = _brailleRecognizer.normalizeMixedText(recognizedText);
    }

    // Remove acentos ANTES de limpar símbolos (senão "Saída" vira "Sa da")
    normalizedText = _stripAccents(normalizedText);

    // Remove parênteses/círculos do OCR: (A) → A
    normalizedText = normalizedText.replaceAllMapped(
      RegExp(r'[\(\[\{]\s*([A-Za-z0-9]+)\s*[\)\]\}]'),
      (m) => m.group(1)!,
    );
    normalizedText =
        normalizedText.replaceAll(RegExp(r'[^\w\s=+\-*/><()]'), ' ');
    normalizedText = _fixCommonOCRErrors(normalizedText).trim();
    return (normalizedText, normalizedText.toLowerCase());
  }

  String _stripAccents(String input) {
    const from = 'áàâãäéèêëíìîïóòôõöúùûüçñÁÀÂÃÄÉÈÊËÍÌÎÏÓÒÔÕÖÚÙÛÜÇÑ';
    const to = 'aaaaaeeeeiiiiooooouuuucnAAAAAEEEEIIIIOOOOOUUUUCN';
    var out = input;
    for (var i = 0; i < from.length; i++) {
      out = out.replaceAll(from[i], to[i]);
    }
    return out;
  }

  Block? _tryParseCondition(String text, Position position, String id) {
    final conditionMatch = RegExp(
      r'([a-z][a-z0-9]*)\s*([><=]+)\s*([a-z][a-z0-9]*|\d+)',
      caseSensitive: false,
    ).firstMatch(text);
    // Evita confundir A = B com condição (exige > ou <, ou ==)
    if (conditionMatch == null) return null;
    final op = conditionMatch.group(2)!;
    if (op == '=') return null;

    final left = _normalizeName(conditionMatch.group(1)!);
    final right = _normalizeName(conditionMatch.group(3)!);
    if (!_isValidVariableOrName(left) || !_isValidVariableOrName(right)) {
      return null;
    }
    print('   ✅ CLASSIFICADO: CONDITION ($left $op $right)');
    return Block(
      id: id,
      type: BlockType.condition,
      position: position,
      parameters: [
        BlockParameter(name: left),
        BlockParameter(name: right, operator: op),
      ],
    );
  }

  bool _looksLikeAssignment(String text) =>
      RegExp(r'[a-z0-9]\s*=\s*[a-z0-9]', caseSensitive: false).hasMatch(text);

  bool _looksLikeOutput(String lower) =>
      RegExp(r'saida|saída|print|output').hasMatch(lower);

  bool _containsKeyword(String lower, List<String> patterns) {
    return patterns.any((pattern) {
      return lower == pattern ||
          RegExp(
            r'(^|\s)' + RegExp.escape(pattern) + r'(\s|$)',
            caseSensitive: false,
          ).hasMatch(lower);
    });
  }

  bool _isOnlyKeyword(String lower, List<String> patterns) {
    final cleaned = lower.replaceAll(RegExp(r'\s+'), ' ').trim();
    return patterns.contains(cleaned);
  }

  String _fixCommonOCRErrors(String text) {
    var fixed = text;
    fixed = fixed.replaceAll(RegExp(r'\b8\s*='), 'A=');
    fixed = fixed.replaceAll(RegExp(r'=\s*8\b'), '=A');
    // Saída mal lida
    fixed = fixed.replaceAll(
      RegExp(r'\b(salda|saiada|saioa|saída|sáida)\b', caseSensitive: false),
      'saida',
    );
    fixed = fixed.replaceAll(
      RegExp(r'\bsen[aã]?o\b', caseSensitive: false),
      'else',
    );
    fixed = fixed.replaceAllMapped(
      RegExp(r'\(([a-z0-9]+)\)', caseSensitive: false),
      (m) => m.group(1)!,
    );
    fixed = fixed.replaceAllMapped(
      RegExp(r'\s*([=+\-*/><]+)\s*'),
      (m) => ' ${m.group(1)} ',
    );
    return fixed.replaceAll(RegExp(r'\s+'), ' ').trim();
  }

  String _normalizeName(String raw) {
    final name = raw.trim();
    if (RegExp(r'^\d+$').hasMatch(name)) return name;
    if (name.length == 1 &&
        RegExp(r'^[a-z]$', caseSensitive: false).hasMatch(name)) {
      return name.toUpperCase();
    }
    return name.toLowerCase();
  }

  bool _isValidVariableOrName(String name) {
    if (name.isEmpty) return false;
    if (RegExp(r'^[a-z]$', caseSensitive: false).hasMatch(name)) return true;
    if (RegExp(r'^\d+$').hasMatch(name)) return true;
    if (RegExp(r'^[a-z][a-z0-9]*$', caseSensitive: false).hasMatch(name)) {
      return true;
    }
    return false;
  }
}
