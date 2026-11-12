import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/app.dart';

void main() {
  testWidgets('app inicia na tela Digitalizar Lógica', (WidgetTester tester) async {
    final previous = FlutterError.onError;
    FlutterError.onError = (details) {
      final msg = details.exceptionAsString();
      if (msg.contains('assets/') || msg.contains('Unable to load')) return;
      previous?.call(details);
    };

    await tester.pumpWidget(
      const ProviderScope(child: BrilleCodeApp()),
    );
    await tester.pump();

    expect(find.text('Digitalizar'), findsOneWidget);
    expect(find.text('Lógica'), findsOneWidget);
    expect(find.textContaining('Galeria'), findsOneWidget);

    FlutterError.onError = previous;
  });
}
