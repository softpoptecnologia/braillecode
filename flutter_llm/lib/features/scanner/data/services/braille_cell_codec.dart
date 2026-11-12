/// Codec de célula Braille 2×3 ↔ Unicode (U+2800–U+28FF).
///
/// Layout dos pontos (padrão):
/// ```
///  1 4
///  2 5
///  3 6
/// ```
/// Bit 0 = ponto 1 … bit 5 = ponto 6.
class BrailleCellCodec {
  BrailleCellCodec._();

  static const Map<(int row, int col), int> dotBits = {
    (0, 0): 0x01, // 1
    (1, 0): 0x02, // 2
    (2, 0): 0x04, // 3
    (0, 1): 0x08, // 4
    (1, 1): 0x10, // 5
    (2, 1): 0x20, // 6
  };

  /// Máscara de 6 bits → caractere Unicode Braille.
  static String fromMask(int mask) {
    final m = mask & 0x3F;
    return String.fromCharCode(0x2800 + m);
  }

  /// Lista de posições ocupadas (row 0–2, col 0–1) → Unicode.
  static String fromDots(Iterable<(int row, int col)> occupied) {
    var mask = 0;
    for (final pos in occupied) {
      mask |= dotBits[pos] ?? 0;
    }
    return fromMask(mask);
  }

  /// Decodifica um caractere Braille Unicode para máscara.
  static int toMask(String brailleChar) {
    if (brailleChar.isEmpty) return 0;
    final code = brailleChar.codeUnitAt(0);
    if (code < 0x2800 || code > 0x28FF) return 0;
    return code - 0x2800;
  }

  /// Letras A–Z em Braille grau 1 (sem números/contractions).
  static final Map<String, String> letterToBraille = {
    for (final e in _letters.entries) e.key: fromMask(e.value),
  };

  static final Map<String, String> brailleToLetter = {
    for (final e in letterToBraille.entries) e.value: e.key,
  };

  // Máscaras padrão grau 1
  static const Map<String, int> _letters = {
    'A': 0x01,
    'B': 0x03,
    'C': 0x09,
    'D': 0x19,
    'E': 0x11,
    'F': 0x0B,
    'G': 0x1B,
    'H': 0x13,
    'I': 0x0A,
    'J': 0x1A,
    'K': 0x05,
    'L': 0x07,
    'M': 0x0D,
    'N': 0x1D,
    'O': 0x15,
    'P': 0x0F,
    'Q': 0x1F,
    'R': 0x17,
    'S': 0x0E,
    'T': 0x1E,
    'U': 0x25,
    'V': 0x27,
    'W': 0x3A,
    'X': 0x2D,
    'Y': 0x3D,
    'Z': 0x35,
  };
}
