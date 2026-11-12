import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:brillecode/core/theme.dart';

class CodeView extends StatelessWidget {
  const CodeView({
    super.key,
    required this.code,
  });

  final String code;

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFF09090B),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: BrilleTheme.primary.withValues(alpha: 0.35)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            decoration: BoxDecoration(
              color: BrilleTheme.surface,
              borderRadius: const BorderRadius.vertical(top: Radius.circular(16)),
              border: Border(
                bottom: BorderSide(
                  color: BrilleTheme.primary.withValues(alpha: 0.25),
                ),
              ),
            ),
            child: Row(
              children: [
                const Icon(Icons.terminal, color: BrilleTheme.primaryMuted, size: 18),
                const SizedBox(width: 8),
                const Expanded(
                  child: Text(
                    'Código Python Gerado',
                    style: TextStyle(
                      color: BrilleTheme.primaryMuted,
                      fontWeight: FontWeight.w600,
                      fontFamily: 'monospace',
                    ),
                  ),
                ),
                IconButton(
                  tooltip: 'Copiar',
                  icon: const Icon(Icons.copy, color: BrilleTheme.text, size: 20),
                  onPressed: () {
                    Clipboard.setData(ClipboardData(text: code));
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text('Código Python copiado!')),
                    );
                  },
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: SelectableText(
              code,
              style: const TextStyle(
                fontFamily: 'monospace',
                fontSize: 15,
                height: 1.45,
                color: BrilleTheme.codeGreen,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
