import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';
import 'package:brillecode/features/scanner/domain/entities/block_parameter.dart';
import 'package:brillecode/features/scanner/data/services/braille_recognizer.dart';

/// Serviço responsável por classificar blocos baseado no texto reconhecido
/// 
/// Suporta reconhecimento de texto comum e Braille, conforme o projeto
/// EduBrailleCode que utiliza blocos físicos com marcações em Braille
class BlockClassifier {
  BlockClassifier({BrailleRecognizer? brailleRecognizer})
      : _brailleRecognizer = brailleRecognizer ?? BrailleRecognizer();

  final BrailleRecognizer _brailleRecognizer;
  /// Classifica um bloco baseado no texto reconhecido
  /// 
  /// Suporta texto comum e Braille, conforme os blocos do projeto EduBrailleCode
  Block? classifyBlock({
    required String recognizedText,
    required Position position,
    required String id,
  }) {
    // Normaliza texto: converte Braille para texto comum se necessário
    String normalizedText = recognizedText;
    if (_brailleRecognizer.containsBraillePatterns(recognizedText)) {
      normalizedText = _brailleRecognizer.normalizeMixedText(recognizedText);
    }
    
    // Remove caracteres especiais que o OCR pode adicionar, mas mantém =, +, -, *, /, >, <
    normalizedText = normalizedText.replaceAll(RegExp(r'[^\w\s=+\-*/><()]'), '');
    
    // Corrige erros comuns de OCR
    normalizedText = _fixCommonOCRErrors(normalizedText);
    
    final text = normalizedText.toLowerCase().trim();
    
    print('BlockClassifier: Classificando texto: "$text" (original: "$recognizedText")');

    // Reconhece tipo START
    if (_matchesPattern(text, ['start', 'inicio', 'início'])) {
      return Block(
        id: id,
        type: BlockType.start,
        position: position,
      );
    }

    // Reconhece atribuições: A = N, B = N, nota1 = 10, media = (nota1 + nota2), etc.
    // Tenta múltiplos padrões para capturar variações do OCR
    final assignmentPatterns = [
      // Padrão para variáveis com números: nota1 = 10, nota2 = 5, media = ...
      RegExp(r'([a-z][a-z0-9]*)\s*=\s*(\d+)', caseSensitive: false), // nota1 = 10, nota2 = 5
      RegExp(r'([a-z][a-z0-9]*)\s*=\s*\(?\s*([a-z][a-z0-9]*)\s*\+\s*([a-z][a-z0-9]*)\s*\)?', caseSensitive: false), // media = (nota1 + nota2)
      RegExp(r'([a-z][a-z0-9]*)\s*=\s*\(?\s*([a-z][a-z0-9]*)\s*([+\-*/])\s*([a-z][a-z0-9]*)\s*\)?', caseSensitive: false), // media = nota1 + nota2
      // Padrões normais (letras únicas)
      RegExp(r'([a-z])\s*=\s*(.+)', caseSensitive: false), // A = N
      RegExp(r'([a-z])\s*=\s*([a-z])', caseSensitive: false), // A = B
      RegExp(r'([a-z])\s*=\s*([a-z])\s*\+\s*([a-z])', caseSensitive: false), // A = B + C
      RegExp(r'([a-z])\s*=\s*([a-z])\s*([+\-*/])\s*([a-z])', caseSensitive: false), // A = B + C
      // Padrões com erros de OCR
      RegExp(r'([a-z0-9])\s*=\s*\(?\s*([a-z0-9]+)', caseSensitive: false), // 8= (N ou A= (N
      RegExp(r'([a-z0-9])\s*=\s*([a-z0-9]+)', caseSensitive: false), // 8=N ou A=N
    ];
    
    for (final pattern in assignmentPatterns) {
      final match = pattern.firstMatch(text);
      if (match != null) {
        var variable = match.group(1) ?? '';
        var expression = match.group(2) ?? '';
        
        // Limpa parênteses e espaços extras
        expression = expression.replaceAll(RegExp(r'[()\s]'), '').trim();
        
        // Se tem operador (grupo 3 ou 4)
        String? operator;
        String? right;
        if (match.groupCount >= 3) {
          operator = match.group(3);
          right = match.groupCount >= 4 ? match.group(4) : null;
        }
        
        // Valida variáveis (aceita letras únicas OU variáveis com números)
        if (!_isValidVariableOrName(variable) || !_isValidVariableOrName(expression)) {
          continue; // Tenta próximo padrão
        }
        
        // Se tem operador e right, valida também
        if (operator != null && right != null && !_isValidVariableOrName(right)) {
          continue;
        }
        
        final parameters = operator != null && right != null
            ? [
                BlockParameter(name: variable),
                BlockParameter(name: expression),
                BlockParameter(name: right, operator: operator),
              ]
            : [
                BlockParameter(name: variable),
                BlockParameter(name: expression),
              ];

        print('BlockClassifier: ✓ Atribuição reconhecida: $variable = $expression${operator != null ? " $operator $right" : ""}');
        return Block(
          id: id,
          type: BlockType.assignment,
          position: position,
          parameters: parameters,
        );
      }
    }
    
    // Reconhece "AB" como possível "A + B" (falta o operador)
    if (text.length == 2 && RegExp(r'^[a-z]{2}$', caseSensitive: false).hasMatch(text)) {
      final first = text[0];
      final second = text[1];
      if (_isValidVariable(first) && _isValidVariable(second)) {
        print('BlockClassifier: ✓ "AB" reconhecido como possível "A + B"');
        // Não classifica diretamente, mas pode ser usado em combinação
      }
    }

    // Reconhece ELSE (deve vir antes de IF porque "else" contém "if")
    if (_matchesPattern(text, ['else', 'senao', 'senão'])) {
      return Block(
        id: id,
        type: BlockType.elseBlock,
        position: position,
      );
    }

    // Reconhece IF
    if (_matchesPattern(text, ['if', 'se'])) {
      return Block(
        id: id,
        type: BlockType.conditional,
        position: position,
      );
    }

    // Reconhece condições: C > N, A < B, media > 6, etc.
    final conditionPatterns = [
      RegExp(r'([a-z][a-z0-9]*)\s*([><=]+)\s*(\d+)', caseSensitive: false), // media > 6, nota1 > 5
      RegExp(r'([a-z])\s*([><=]+)\s*([a-z0-9]+)', caseSensitive: false), // A > B, C > N
    ];
    
    for (final pattern in conditionPatterns) {
      final match = pattern.firstMatch(text);
      if (match != null) {
        final left = match.group(1) ?? '';
        final operator = match.group(2) ?? '';
        final right = match.group(3) ?? '';

        if (_isValidVariableOrName(left) && _isValidVariableOrName(right)) {
          return Block(
            id: id,
            type: BlockType.condition,
            position: position,
            parameters: [
              BlockParameter(name: left),
              BlockParameter(name: right, operator: operator),
            ],
          );
        }
      }
    }

    // Reconhece SAÍDA: Saida A, Saida B, print A, ou apenas "A" após "saida" ou "AP" (saida A)
    final outputMatch = RegExp(r'(saida|saída|print|output)\s*([a-z])', caseSensitive: false).firstMatch(text);
    if (outputMatch != null) {
      final variable = outputMatch.group(2) ?? '';
      print('BlockClassifier: ✓ Saída reconhecida: $variable');
      return Block(
        id: id,
        type: BlockType.output,
        position: position,
        parameters: [BlockParameter(name: variable)],
      );
    }
    
    // Reconhece "AP" como "saida A" (OCR pode reconhecer "saida A" como "AP")
    if (text == 'ap' || text.startsWith('ap')) {
      print('BlockClassifier: ✓ "AP" reconhecido como saída A');
      return Block(
        id: id,
        type: BlockType.output,
        position: position,
        parameters: [BlockParameter(name: 'A')],
      );
    }
    
    // Reconhece "Re" como possível saída (pode ser parte de "saida" ou outro comando)
    if (text == 're' && text.length == 2) {
      print('BlockClassifier: ✓ "Re" pode ser saída, mas não classificado (texto muito curto)');
      // Não classifica, pode ser parte de outra palavra
    }

    print('BlockClassifier: ✗ Não foi possível classificar: "$text"');
    return null;
  }

  /// Verifica se o texto corresponde a algum padrão
  /// Usa match de palavras completas para evitar falsos positivos (ex: "else" contém "if")
  bool _matchesPattern(String text, List<String> patterns) {
    return patterns.any((pattern) {
      // Match exato ou palavra completa
      return text == pattern || 
             RegExp(r'\b' + RegExp.escape(pattern) + r'\b', caseSensitive: false).hasMatch(text);
    });
  }

  /// Corrige erros comuns de OCR
  /// Ex: 8 → A ou B, 0 → O, 5 → S, etc.
  String _fixCommonOCRErrors(String text) {
    // Substituições comuns de OCR
    // 8 pode ser A ou B (dependendo do contexto, mas geralmente é A)
    // 0 pode ser O
    // 5 pode ser S
    // 1 pode ser I ou l
    String fixed = text;
    
    // Se tem "8=" provavelmente é "A=" ou "B="
    fixed = fixed.replaceAll(RegExp(r'\b8\s*='), 'A=');
    fixed = fixed.replaceAll(RegExp(r'=\s*8\b'), '=A');
    
    // Remove parênteses extras que OCR pode adicionar
    fixed = fixed.replaceAll(RegExp(r'\(([a-z0-9]+)\)'), r'$1');
    
    return fixed;
  }

  /// Corrige nome de variável (8 → A, 0 → O, etc.)
  String _fixVariableName(String name) {
    if (name.isEmpty) return name;
    
    // Remove espaços e caracteres especiais
    name = name.trim().replaceAll(RegExp(r'[^a-z0-9]'), '');
    
    // Corrige erros comuns
    if (name == '8') return 'A'; // 8 geralmente é A mal reconhecido
    if (name == '0') return 'O';
    if (name == '5') return 'S';
    if (name == '1') return 'I';
    
    return name.toLowerCase();
  }

  /// Valida se é uma variável válida (A, B, C, N, etc.)
  bool _isValidVariable(String name) {
    if (name.isEmpty) return false;
    // Aceita letras únicas (A, B, C, N) ou números que podem ser letras mal reconhecidas
    return RegExp(r'^[a-z]$', caseSensitive: false).hasMatch(name) ||
           RegExp(r'^[0-9]$').hasMatch(name); // Aceita números temporariamente para correção
  }
  
  /// Valida se é uma variável válida OU nome de variável com números (nota1, media, etc.)
  bool _isValidVariableOrName(String name) {
    if (name.isEmpty) return false;
    // Aceita letras únicas (A, B, C, N)
    if (RegExp(r'^[a-z]$', caseSensitive: false).hasMatch(name)) return true;
    // Aceita números
    if (RegExp(r'^\d+$').hasMatch(name)) return true;
    // Aceita variáveis com números (nota1, nota2, media, etc.)
    if (RegExp(r'^[a-z][a-z0-9]*$', caseSensitive: false).hasMatch(name)) return true;
    return false;
  }

}

