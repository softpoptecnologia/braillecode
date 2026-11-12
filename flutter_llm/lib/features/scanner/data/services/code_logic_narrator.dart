/// Transforma código Python em narração clara em português,
/// explicando variáveis e a lógica construída (não só lendo símbolos).
class CodeLogicNarrator {
  const CodeLogicNarrator();

  String narrate(String pythonCode) {
    final lines = pythonCode
        .split('\n')
        .map((l) => l.replaceAll('\t', '    '))
        .where((l) {
          final t = l.trim();
          return t.isNotEmpty && !t.startsWith('#');
        })
        .toList();

    if (lines.isEmpty) {
      return 'Não consegui identificar um programa nos blocos. '
          'Tente outra foto com os blocos bem enquadrados.';
    }

    final buffer = StringBuffer();
    buffer.write('Pronto. Li os blocos e montei o seguinte programa. ');

    final variables = <String>{};
    var step = 0;
    var i = 0;

    while (i < lines.length) {
      final raw = lines[i];
      final indent = _indentLevel(raw);
      final line = raw.trim();

      if (line.startsWith('if ') && line.endsWith(':')) {
        step++;
        final condition = line.substring(3, line.length - 1).trim();
        buffer.write(
          'Passo $step: há uma decisão. '
          'Se ${_describeExpression(condition)}, então: ',
        );
        i++;
        final thenParts = <String>[];
        while (i < lines.length && _indentLevel(lines[i]) > indent) {
          final inner = lines[i].trim();
          if (inner.startsWith('else:') ||
              (inner.startsWith('elif ') && inner.endsWith(':'))) {
            break;
          }
          thenParts.add(_describeStatement(inner, variables));
          i++;
        }
        if (thenParts.isEmpty) {
          buffer.write('nenhuma ação foi definida para o caso verdadeiro. ');
        } else {
          buffer.write('${thenParts.join(' Depois, ')}. ');
        }

        if (i < lines.length && lines[i].trim() == 'else:') {
          buffer.write('Caso contrário: ');
          i++;
          final elseParts = <String>[];
          while (i < lines.length && _indentLevel(lines[i]) > indent) {
            elseParts.add(_describeStatement(lines[i].trim(), variables));
            i++;
          }
          if (elseParts.isEmpty) {
            buffer.write('nenhuma ação no senão. ');
          } else {
            buffer.write('${elseParts.join(' Depois, ')}. ');
          }
        }
        continue;
      }

      step++;
      buffer.write('Passo $step: ${_describeStatement(line, variables)}. ');
      i++;
    }

    if (variables.isNotEmpty) {
      final names = variables.toList()..sort();
      buffer.write(
        names.length == 1
            ? 'A variável usada foi ${names.first}. '
            : 'As variáveis usadas foram ${names.join(', ')}. ',
      );
    }

    buffer.write('Esse é o programa construído a partir dos seus blocos.');
    return buffer.toString().replaceAll(RegExp(r'\s+'), ' ').trim();
  }

  int _indentLevel(String line) {
    final match = RegExp(r'^ *').firstMatch(line);
    return (match?.group(0)?.length ?? 0) ~/ 2;
  }

  String _describeStatement(String line, Set<String> variables) {
    final printMatch = RegExp(
      r'^print\s*\((.*)\)\s*$',
      caseSensitive: false,
    ).firstMatch(line);
    if (printMatch != null) {
      final inside = printMatch.group(1)!.trim();
      return 'mostro na saída ${_describeExpression(inside)}';
    }

    final assignMatch = RegExp(
      r'^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$',
    ).firstMatch(line);
    if (assignMatch != null) {
      final name = assignMatch.group(1)!;
      final value = assignMatch.group(2)!.trim();
      variables.add(name);
      return 'li a variável $name e guardei nela o valor ${_describeExpression(value)}';
    }

    if (line == 'pass') {
      return 'não faço nada neste ponto';
    }

    return 'executo ${_describeExpression(line)}';
  }

  String _describeExpression(String expression) {
    var e = expression.trim();

    // Strings literais
    final strMatch = RegExp(r'''^["'](.*)["']$''').firstMatch(e);
    if (strMatch != null) {
      return 'o texto "${strMatch.group(1)}"';
    }

    // Número puro
    if (RegExp(r'^-?\d+(\.\d+)?$').hasMatch(e)) {
      return e;
    }

    e = e
        .replaceAll('<=', ' menor ou igual a ')
        .replaceAll('>=', ' maior ou igual a ')
        .replaceAll('==', ' igual a ')
        .replaceAll('!=', ' diferente de ')
        .replaceAll(' and ', ' e ')
        .replaceAll(' or ', ' ou ')
        .replaceAll(' not ', ' não ')
        .replaceAll('+', ' mais ')
        .replaceAll('-', ' menos ')
        .replaceAll('*', ' vezes ')
        .replaceAll('/', ' dividido por ')
        .replaceAll('%', ' resto da divisão por ')
        .replaceAll('>', ' maior que ')
        .replaceAll('<', ' menor que ')
        .replaceAll('=', ' igual a ')
        .replaceAll(RegExp(r'\s+'), ' ')
        .trim();

    return e;
  }
}
