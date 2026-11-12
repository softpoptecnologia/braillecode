import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/theme.dart';
import 'package:brillecode/features/scanner/presentation/providers/scanner_provider.dart';
import 'package:brillecode/features/scanner/presentation/providers/ast_provider.dart';
import 'package:brillecode/features/generator/presentation/providers/code_provider.dart';
import 'package:brillecode/features/scanner/presentation/widgets/block_list_view.dart';
import 'package:brillecode/features/generator/presentation/widgets/code_view.dart';
import 'package:brillecode/features/accessibility/presentation/pages/settings_page.dart';
import 'package:brillecode/features/accessibility/presentation/providers/accessibility_provider.dart';

class ResultPage extends ConsumerStatefulWidget {
  const ResultPage({
    super.key,
    required this.imageBytes,
  });

  final Uint8List imageBytes;

  @override
  ConsumerState<ResultPage> createState() => _ResultPageState();
}

class _ResultPageState extends ConsumerState<ResultPage>
    with SingleTickerProviderStateMixin {
  late final TabController _tabs;

  @override
  void initState() {
    super.initState();
    _tabs = TabController(length: 3, vsync: this);
    WidgetsBinding.instance.addPostFrameCallback((_) => _processImage());
  }

  @override
  void dispose() {
    _tabs.dispose();
    super.dispose();
  }

  Future<void> _processImage() async {
    final narration = ref.read(narrationServiceProvider);
    final access = ref.read(accessibilityProvider.notifier);
    try {
      await ref.read(scannerStateProvider.notifier).detectBlocks(widget.imageBytes);
      final scannerState = ref.read(scannerStateProvider);

      if (scannerState.error != null) {
        await narration.speak(
          'Erro no reconhecimento. ${scannerState.error}',
        );
        return;
      }

      if (scannerState.blocks.isEmpty) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(
                kIsWeb
                    ? 'OCR não funciona no navegador. Use o celular Android.'
                    : 'Nenhum bloco reconhecido. Veja a aba OCR.',
              ),
              duration: const Duration(seconds: 5),
            ),
          );
        }
        await narration.narrateResult(blocks: const []);
        if (mounted) _tabs.animateTo(1);
        return;
      }

      await ref
          .read(astStateProvider.notifier)
          .parseBlocks(scannerState.blocks);
      final astState = ref.read(astStateProvider);
      if (astState.error != null || astState.ast.isEmpty) {
        await narration.narrateResult(blocks: scannerState.blocks);
        if (mounted) _tabs.animateTo(0);
        return;
      }

      await ref.read(codeStateProvider.notifier).generateCode(astState.ast);
      final codeState = ref.read(codeStateProvider);

      await narration.narrateResult(
        blocks: scannerState.blocks,
        pythonCode: codeState.code,
      );
      if (mounted) _tabs.animateTo(2);
      await access.lightFeedback();
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Erro ao processar: $e')),
        );
      }
    }
  }

  void _copyCode() {
    final code = ref.read(codeStateProvider).code;
    if (code == null) return;
    ref.read(accessibilityProvider.notifier).lightFeedback();
    Clipboard.setData(ClipboardData(text: code));
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Código Python copiado!')),
    );
  }

  @override
  Widget build(BuildContext context) {
    final scannerState = ref.watch(scannerStateProvider);
    final astState = ref.watch(astStateProvider);
    final codeState = ref.watch(codeStateProvider);
    final settings = ref.watch(accessibilityProvider);
    final narration = ref.watch(narrationServiceProvider);
    final loading = scannerState.isLoading ||
        astState.isLoading ||
        codeState.isLoading;

    return Scaffold(
      backgroundColor: BrilleTheme.background,
      appBar: AppBar(
        title: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Resultado da IA', style: TextStyle(fontSize: 18)),
            Text(
              'Blocos → Python',
              style: TextStyle(
                fontSize: 12,
                color: BrilleTheme.primaryMuted,
                fontWeight: FontWeight.w500,
              ),
            ),
          ],
        ),
        actions: [
          IconButton(
            icon: Icon(
              settings.voiceEnabled ? Icons.volume_up : Icons.volume_off,
            ),
            tooltip: settings.voiceEnabled ? 'Narrar' : 'Voz desligada',
            onPressed: loading || !settings.voiceEnabled
                ? null
                : () => narration.narrateNow(
                      blocks: scannerState.blocks,
                      pythonCode: codeState.code,
                    ),
          ),
          IconButton(
            icon: const Icon(Icons.settings),
            tooltip: 'Acessibilidade',
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => const SettingsPage()),
              );
            },
          ),
          if (codeState.code != null)
            IconButton(
              icon: const Icon(Icons.copy),
              tooltip: 'Copiar Python',
              onPressed: _copyCode,
            ),
        ],
        bottom: TabBar(
          controller: _tabs,
          tabs: const [
            Tab(text: 'Blocos'),
            Tab(text: 'OCR'),
            Tab(text: 'Python'),
          ],
        ),
      ),
      body: loading
          ? const _ScanningView()
          : TabBarView(
              controller: _tabs,
              children: [
                _BlocksTab(scannerState: scannerState),
                _OcrTab(scannerState: scannerState),
                _PythonTab(code: codeState.code, error: codeState.error),
              ],
            ),
      bottomNavigationBar: loading
          ? null
          : SafeArea(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 16),
                child: OutlinedButton.icon(
                  onPressed: () => Navigator.pop(context),
                  icon: const Icon(Icons.refresh),
                  label: const Text('Nova digitalização'),
                ),
              ),
            ),
    );
  }
}

class _ScanningView extends StatelessWidget {
  const _ScanningView();

  @override
  Widget build(BuildContext context) {
    return const Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          SizedBox(
            width: 72,
            height: 72,
            child: CircularProgressIndicator(
              color: BrilleTheme.primary,
              strokeWidth: 4,
            ),
          ),
          SizedBox(height: 24),
          Text(
            'Lendo os blocos...',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
          ),
          SizedBox(height: 8),
          Text(
            'OCR → classificação → Python',
            style: TextStyle(color: BrilleTheme.textMuted),
          ),
        ],
      ),
    );
  }
}

class _BlocksTab extends StatelessWidget {
  const _BlocksTab({required this.scannerState});
  final ScannerState scannerState;

  @override
  Widget build(BuildContext context) {
    if (scannerState.blocks.isEmpty) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Text(
            'Nenhum bloco classificado.\nVeja a aba OCR para o texto lido.',
            textAlign: TextAlign.center,
            style: TextStyle(color: BrilleTheme.textMuted, fontSize: 16),
          ),
        ),
      );
    }
    return SingleChildScrollView(
      padding: const EdgeInsets.only(top: 12, bottom: 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: Text(
              '${scannerState.blocks.length} bloco(s) identificados',
              style: const TextStyle(
                color: BrilleTheme.primaryMuted,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          BlockListView(blocks: scannerState.blocks),
        ],
      ),
    );
  }
}

class _OcrTab extends StatelessWidget {
  const _OcrTab({required this.scannerState});
  final ScannerState scannerState;

  @override
  Widget build(BuildContext context) {
    if (scannerState.rawOcrLines.isEmpty) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Text(
            'O OCR não leu nenhum texto nesta foto.\nMelhore a luz e o contraste do texto.',
            textAlign: TextAlign.center,
            style: TextStyle(color: BrilleTheme.textMuted, fontSize: 16),
          ),
        ),
      );
    }
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        const Text(
          'Texto lido na foto',
          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
        ),
        const SizedBox(height: 12),
        ...scannerState.rawOcrLines.map(
          (line) => Container(
            width: double.infinity,
            margin: const EdgeInsets.only(bottom: 8),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: BrilleTheme.surface,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: BrilleTheme.border),
            ),
            child: Text(
              line,
              style: const TextStyle(fontFamily: 'monospace', fontSize: 15),
            ),
          ),
        ),
      ],
    );
  }
}

class _PythonTab extends StatelessWidget {
  const _PythonTab({required this.code, this.error});
  final String? code;
  final String? error;

  @override
  Widget build(BuildContext context) {
    if (error != null) {
      return Center(child: Text(error!, textAlign: TextAlign.center));
    }
    if (code == null || code!.trim().isEmpty) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Text(
            'Ainda não foi possível gerar Python.\nConfira se os blocos formam if/else válidos.',
            textAlign: TextAlign.center,
            style: TextStyle(color: BrilleTheme.textMuted, fontSize: 16),
          ),
        ),
      );
    }
    return SingleChildScrollView(child: CodeView(code: code!));
  }
}
