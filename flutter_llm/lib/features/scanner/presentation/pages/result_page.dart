import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/theme.dart';
import 'package:brillecode/features/accessibility/presentation/pages/settings_page.dart';
import 'package:brillecode/features/accessibility/presentation/providers/accessibility_provider.dart';
import 'package:brillecode/features/generator/presentation/widgets/code_view.dart';
import 'package:brillecode/features/scanner/data/services/code_logic_narrator.dart';
import 'package:brillecode/features/scanner/data/services/gemini_service.dart';

class ResultPage extends ConsumerStatefulWidget {
  const ResultPage({
    super.key,
    required this.imageBytes,
  });

  final Uint8List imageBytes;

  @override
  ConsumerState<ResultPage> createState() => _ResultPageState();
}

class _ResultPageState extends ConsumerState<ResultPage> {
  static const _narrator = CodeLogicNarrator();

  bool _loading = true;
  String _status = 'Lendo os blocos da foto...';
  String? _code;
  String? _explanation;
  String? _error;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _processImage());
  }

  String _statusLabel(GeminiUserStatus status) {
    switch (status) {
      case GeminiUserStatus.preparing:
        return 'Preparando a foto...';
      case GeminiUserStatus.reading:
        return 'Lendo os blocos e montando o programa...';
      case GeminiUserStatus.busyRetrying:
        return 'Ainda interpretando. Um instante...';
      case GeminiUserStatus.almostDone:
        return 'Quase pronto...';
    }
  }

  Future<void> _processImage() async {
    final narration = ref.read(narrationServiceProvider);
    final access = ref.read(accessibilityProvider.notifier);

    setState(() {
      _loading = true;
      _status = 'Lendo os blocos da foto...';
      _error = null;
      _code = null;
      _explanation = null;
    });

    try {
      await narration.speak(
        'Estou lendo os blocos da foto para entender o programa.',
      );
      final code = await processImageWithGemini(
        widget.imageBytes,
        onStatus: (status) {
          if (!mounted) return;
          setState(() => _status = _statusLabel(status));
        },
      );
      if (!mounted) return;

      final explanation = _narrator.narrate(code);
      setState(() {
        _code = code;
        _explanation = explanation;
        _loading = false;
      });

      await narration.speak(explanation);
      await access.lightFeedback();
    } catch (e) {
      if (!mounted) return;
      final friendly = e
          .toString()
          .replaceFirst('Bad state: ', '')
          .replaceFirst('Exception: ', '');
      setState(() {
        _error = friendly;
        _loading = false;
      });
      await narration.speak(friendly);
    }
  }

  Future<void> _speakAgain() async {
    final text = _explanation;
    if (text == null) return;
    await ref.read(narrationServiceProvider).speak(text);
  }

  void _copyCode() {
    final code = _code;
    if (code == null) return;
    ref.read(accessibilityProvider.notifier).lightFeedback();
    Clipboard.setData(ClipboardData(text: code));
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Código Python copiado!')),
    );
  }

  @override
  Widget build(BuildContext context) {
    final settings = ref.watch(accessibilityProvider);

    return Scaffold(
      backgroundColor: BrilleTheme.background,
      appBar: AppBar(
        title: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Resultado', style: TextStyle(fontSize: 18)),
            Text(
              'Blocos → Programa',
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
            tooltip: settings.voiceEnabled ? 'Ouvir explicação' : 'Voz desligada',
            onPressed: _loading || !settings.voiceEnabled || _explanation == null
                ? null
                : _speakAgain,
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
          if (_code != null)
            IconButton(
              icon: const Icon(Icons.copy),
              tooltip: 'Copiar Python',
              onPressed: _copyCode,
            ),
        ],
      ),
      body: _loading
          ? _ScanningView(status: _status)
          : _error != null
              ? _ErrorView(message: _error!, onRetry: _processImage)
              : SingleChildScrollView(
                  padding: const EdgeInsets.only(bottom: 24),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Padding(
                        padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
                        child: ClipRRect(
                          borderRadius: BorderRadius.circular(12),
                          child: AspectRatio(
                            aspectRatio: 4 / 3,
                            child: Image.memory(
                              widget.imageBytes,
                              fit: BoxFit.cover,
                            ),
                          ),
                        ),
                      ),
                      if (_explanation != null)
                        Padding(
                          padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
                          child: Semantics(
                            liveRegion: true,
                            child: Container(
                              width: double.infinity,
                              padding: const EdgeInsets.all(16),
                              decoration: BoxDecoration(
                                color: BrilleTheme.surface,
                                borderRadius: BorderRadius.circular(12),
                                border: Border.all(color: BrilleTheme.border),
                              ),
                              child: Text(
                                _explanation!,
                                style: const TextStyle(
                                  fontSize: 16,
                                  height: 1.45,
                                ),
                              ),
                            ),
                          ),
                        ),
                      CodeView(code: _code!),
                    ],
                  ),
                ),
      bottomNavigationBar: _loading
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
  const _ScanningView({required this.status});

  final String status;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const SizedBox(
              width: 72,
              height: 72,
              child: CircularProgressIndicator(
                color: BrilleTheme.primary,
                strokeWidth: 4,
              ),
            ),
            const SizedBox(height: 24),
            const Text(
              'Interpretando os blocos',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 8),
            Text(
              status,
              textAlign: TextAlign.center,
              style: const TextStyle(color: BrilleTheme.textMuted, fontSize: 15),
            ),
          ],
        ),
      ),
    );
  }
}

class _ErrorView extends StatelessWidget {
  const _ErrorView({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Icon(Icons.error_outline, size: 48, color: Colors.orangeAccent),
          const SizedBox(height: 16),
          Text(
            message,
            textAlign: TextAlign.center,
            style: const TextStyle(fontSize: 16, color: BrilleTheme.textMuted),
          ),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: onRetry,
            icon: const Icon(Icons.refresh),
            label: const Text('Tentar novamente'),
          ),
        ],
      ),
    );
  }
}
