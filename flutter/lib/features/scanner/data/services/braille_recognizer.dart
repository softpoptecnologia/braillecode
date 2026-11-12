import 'package:brillecode/features/scanner/data/services/braille_cell_codec.dart';

/// Converte sequência Unicode Braille → texto/comandos EduBrailleCode.
///
/// Não detecta pontos na foto — isso é [BrailleDotDetector].
/// Aqui só o dicionário célula(s) → start/if/A/=/….
class BrailleRecognizer {
  /// Palavras/comandos compostos (maior primeiro na decodificação).
  static final Map<String, String> brailleToText = {
    // Comandos
    '⠎⠞⠁⠗⠞': 'start',
    '⠊⠋': 'if',
    '⠑⠇⠎⠑': 'else',
    '⠎⠁⠊⠙⠁': 'saida',
    '⠎⠁⠊⠙': 'saida',
    // Operadores (inclui prefixos comuns de grau 1)
    '⠶': '=',
    '⠐⠨': '+',
    '⠨': '+',
    '⠐⠤': '-',
    '⠤': '-',
    '⠐⠦': '>',
    '⠦': '>',
    '⠐⠣': '<',
    '⠣': '<',
    '⠐⠔': '*',
    '⠐⠌': '/',
    // Letras A–Z
    ...BrailleCellCodec.brailleToLetter,
  };

  String? convertBrailleToText(String brailleText) {
    final normalized = brailleText.trim().replaceAll(' ', '');
    if (normalized.isEmpty) return null;

    if (brailleToText.containsKey(normalized)) {
      return brailleToText[normalized];
    }

    final composite = _recognizeCompositePattern(normalized);
    if (composite != null) return composite;

    // Decodifica célula a célula / palavra a palavra
    return _decodeSequence(normalized);
  }

  String? _recognizeCompositePattern(String brailleText) {
    // A ⠶ N  →  A = N
    for (final opEntry in [
      ('⠶', '='),
      ('⠐⠦', '>'),
      ('⠦', '>'),
      ('⠐⠣', '<'),
      ('⠣', '<'),
      ('⠐⠨', '+'),
      ('⠨', '+'),
    ]) {
      final op = opEntry.$1;
      final symbol = opEntry.$2;
      if (!brailleText.contains(op)) continue;
      final parts = brailleText.split(op);
      if (parts.length != 2) continue;
      final left = _cellOrWord(parts[0]);
      final right = _cellOrWord(parts[1]);
      if (left != null && right != null) {
        return '$left $symbol $right';
      }
    }

    // A ⠨ B com "=" implícito já tratado; C = A + B: C ⠶ A ⠨ B
    if (brailleText.contains('⠶') &&
        (brailleText.contains('⠨') || brailleText.contains('⠐⠨'))) {
      final eqParts = brailleText.split('⠶');
      if (eqParts.length == 2) {
        final variable = _cellOrWord(eqParts[0]);
        final expr = eqParts[1];
        String? left;
        String? right;
        String operator = '+';
        for (final o in ['⠐⠨', '⠨', '⠐⠤', '⠤', '⠐⠔', '⠐⠌']) {
          if (expr.contains(o)) {
            final p = expr.split(o);
            if (p.length == 2) {
              left = _cellOrWord(p[0]);
              right = _cellOrWord(p[1]);
              operator = brailleToText[o] ?? '+';
              break;
            }
          }
        }
        if (variable != null && left != null && right != null) {
          return '$variable = $left $operator $right';
        }
      }
    }

    return null;
  }

  String? _cellOrWord(String braille) {
    if (braille.isEmpty) return null;
    if (brailleToText.containsKey(braille)) return brailleToText[braille];
    // Sequência de letras
    final buf = StringBuffer();
    for (final ch in braille.split('')) {
      final letter = brailleToText[ch];
      if (letter == null) return null;
      buf.write(letter);
    }
    return buf.toString();
  }

  String? _decodeSequence(String braille) {
    // Longest-match greedy
    final keys = brailleToText.keys.toList()
      ..sort((a, b) => b.length.compareTo(a.length));

    final out = StringBuffer();
    var i = 0;
    while (i < braille.length) {
      var matched = false;
      for (final key in keys) {
        if (braille.startsWith(key, i)) {
          if (out.isNotEmpty) out.write(' ');
          out.write(brailleToText[key]);
          i += key.length;
          matched = true;
          break;
        }
      }
      if (!matched) {
        // Pula célula desconhecida
        i += 1;
      }
    }
    final result = out.toString().trim();
    return result.isEmpty ? null : result;
  }

  bool containsBraillePatterns(String text) {
    return RegExp(r'[\u2800-\u28FF]').hasMatch(text);
  }

  String normalizeMixedText(String text) {
    if (!containsBraillePatterns(text)) return text;

    // Se a linha inteira é Braille, converte de uma vez
    final onlyBraille = text.replaceAll(RegExp(r'[^\u2800-\u28FF]'), '');
    if (onlyBraille.isNotEmpty && onlyBraille.length >= text.trim().length * 0.6) {
      final converted = convertBrailleToText(onlyBraille);
      if (converted != null) return converted;
    }

    final converted = convertBrailleToText(text);
    return converted ?? text;
  }
}
