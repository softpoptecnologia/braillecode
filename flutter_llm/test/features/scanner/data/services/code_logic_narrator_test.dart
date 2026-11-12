import 'package:flutter_test/flutter_test.dart';
import 'package:brillecode/features/scanner/data/services/code_logic_narrator.dart';

void main() {
  const narrator = CodeLogicNarrator();

  test('explica atribuição de variável', () {
    final text = narrator.narrate('A = 5');
    expect(text, contains('variável A'));
    expect(text, contains('5'));
    expect(text.toLowerCase(), isNot(contains('print')));
  });

  test('explica if/else e saída', () {
    const code = '''
A = 5
B = 3
if A > B:
    print(A)
else:
    print(B)
''';
    final text = narrator.narrate(code);
    expect(text, contains('decisão'));
    expect(text, contains('maior que'));
    expect(text, contains('mostro na saída'));
    expect(text, contains('Caso contrário'));
    expect(text, contains('variáveis'));
  });
}
