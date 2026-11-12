import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/theme.dart';
import 'package:brillecode/features/accessibility/domain/accessibility_settings.dart';
import 'package:brillecode/features/accessibility/presentation/providers/accessibility_provider.dart';

class SettingsPage extends ConsumerStatefulWidget {
  const SettingsPage({super.key});

  @override
  ConsumerState<SettingsPage> createState() => _SettingsPageState();
}

class _SettingsPageState extends ConsumerState<SettingsPage> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      ref
          .read(accessibilityProvider.notifier)
          .announcePage('Página de configurações de acessibilidade');
    });
  }

  @override
  Widget build(BuildContext context) {
    final settings = ref.watch(accessibilityProvider);
    final notifier = ref.read(accessibilityProvider.notifier);

    return Scaffold(
      backgroundColor: BrilleTheme.background,
      appBar: AppBar(
        title: const Text('Configurações'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () {
            notifier.lightFeedback();
            Navigator.pop(context);
          },
        ),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          _SectionCard(
            icon: Icons.volume_up,
            title: 'Áudio',
            children: [
              _SwitchTile(
                title: 'Assistência por voz',
                subtitle: 'Ativa ou desativa a narração',
                value: settings.voiceEnabled,
                onChanged: notifier.setVoiceEnabled,
              ),
              _SwitchTile(
                title: 'Ler ao completar escaneamento',
                subtitle: 'Narra os blocos ao terminar',
                value: settings.readOnScanComplete,
                enabled: settings.voiceEnabled,
                onChanged: notifier.setReadOnScanComplete,
              ),
              _SwitchTile(
                title: 'Ler código automaticamente',
                subtitle: 'Inclui o Python na narração',
                value: settings.autoReadCode,
                enabled: settings.voiceEnabled,
                onChanged: notifier.setAutoReadCode,
              ),
              _SliderTile(
                title: 'Velocidade da voz',
                value: settings.audioSpeed,
                enabled: settings.voiceEnabled,
                label: '${settings.audioSpeed.toStringAsFixed(1)}x',
                onChanged: notifier.setAudioSpeed,
              ),
              _SliderTile(
                title: 'Tom da voz',
                value: settings.audioPitch,
                enabled: settings.voiceEnabled,
                label: settings.audioPitch.toStringAsFixed(1),
                onChanged: notifier.setAudioPitch,
              ),
            ],
          ),
          const SizedBox(height: 16),
          _SectionCard(
            icon: Icons.visibility,
            title: 'Visual',
            children: [
              const Padding(
                padding: EdgeInsets.fromLTRB(16, 8, 16, 4),
                child: Text(
                  'Tamanho da fonte',
                  style: TextStyle(fontWeight: FontWeight.w600),
                ),
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
                child: Row(
                  children: AppFontSize.values.map((size) {
                    final selected = settings.fontSize == size;
                    return Expanded(
                      child: Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 4),
                        child: ChoiceChip(
                          label: Text(
                            size == AppFontSize.small
                                ? 'A'
                                : size == AppFontSize.medium
                                    ? 'A'
                                    : size == AppFontSize.large
                                        ? 'A+'
                                        : 'A++',
                            style: TextStyle(
                              fontSize: size == AppFontSize.small
                                  ? 12
                                  : size == AppFontSize.medium
                                      ? 14
                                      : size == AppFontSize.large
                                          ? 16
                                          : 18,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          selected: selected,
                          selectedColor: BrilleTheme.primary,
                          onSelected: (_) => notifier.setFontSize(size),
                        ),
                      ),
                    );
                  }).toList(),
                ),
              ),
              _SwitchTile(
                title: 'Alto contraste',
                subtitle: 'Aumenta o contraste das cores',
                value: settings.highContrast,
                onChanged: notifier.setHighContrast,
              ),
              _SwitchTile(
                title: 'Modo daltônico',
                subtitle: 'Ajusta cores para daltonismo',
                value: settings.colorBlindMode,
                onChanged: notifier.setColorBlindMode,
              ),
            ],
          ),
          const SizedBox(height: 16),
          _SectionCard(
            icon: Icons.record_voice_over,
            title: 'Navegação',
            children: [
              _SwitchTile(
                title: 'Anunciar mudanças de página',
                subtitle: 'Fala ao abrir telas principais',
                value: settings.announcePageChanges,
                enabled: settings.voiceEnabled,
                onChanged: notifier.setAnnouncePageChanges,
              ),
            ],
          ),
          const SizedBox(height: 16),
          _SectionCard(
            icon: Icons.vibration,
            title: 'Feedback',
            children: [
              _SwitchTile(
                title: 'Feedback háptico',
                subtitle: 'Vibração ao tocar opções',
                value: settings.hapticFeedback,
                onChanged: notifier.setHapticFeedback,
              ),
              _SwitchTile(
                title: 'Feedback sonoro',
                subtitle: 'Som ao interagir',
                value: settings.soundFeedback,
                onChanged: notifier.setSoundFeedback,
              ),
            ],
          ),
          const SizedBox(height: 24),
          OutlinedButton.icon(
            style: OutlinedButton.styleFrom(
              foregroundColor: Colors.redAccent,
              side: const BorderSide(color: Colors.redAccent, width: 2),
              minimumSize: const Size.fromHeight(52),
            ),
            onPressed: () async {
              await notifier.reset();
              if (context.mounted) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('Configurações resetadas')),
                );
              }
            },
            icon: const Icon(Icons.restart_alt),
            label: const Text('Resetar configurações'),
          ),
          const SizedBox(height: 32),
        ],
      ),
    );
  }
}

class _SectionCard extends StatelessWidget {
  const _SectionCard({
    required this.icon,
    required this.title,
    required this.children,
  });

  final IconData icon;
  final String title;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: BrilleTheme.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: BrilleTheme.primary.withValues(alpha: 0.35),
          width: 2,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: Row(
              children: [
                Icon(icon, color: BrilleTheme.primaryMuted),
                const SizedBox(width: 10),
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ),
          ...children,
          const SizedBox(height: 8),
        ],
      ),
    );
  }
}

class _SwitchTile extends StatelessWidget {
  const _SwitchTile({
    required this.title,
    required this.subtitle,
    required this.value,
    required this.onChanged,
    this.enabled = true,
  });

  final String title;
  final String subtitle;
  final bool value;
  final bool enabled;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) {
    return SwitchListTile(
      value: value,
      onChanged: enabled ? onChanged : null,
      activeColor: BrilleTheme.primary,
      title: Text(title, style: const TextStyle(fontWeight: FontWeight.w600)),
      subtitle: Text(
        subtitle,
        style: const TextStyle(color: BrilleTheme.textMuted, fontSize: 12),
      ),
    );
  }
}

class _SliderTile extends StatelessWidget {
  const _SliderTile({
    required this.title,
    required this.value,
    required this.label,
    required this.onChanged,
    this.enabled = true,
  });

  final String title;
  final double value;
  final String label;
  final bool enabled;
  final ValueChanged<double> onChanged;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  title,
                  style: TextStyle(
                    fontWeight: FontWeight.w600,
                    color: enabled ? null : BrilleTheme.textMuted,
                  ),
                ),
              ),
              Text(
                label,
                style: const TextStyle(
                  color: BrilleTheme.primaryMuted,
                  fontFamily: 'monospace',
                ),
              ),
            ],
          ),
          Slider(
            value: value,
            min: 0.5,
            max: 2.0,
            divisions: 15,
            activeColor: BrilleTheme.primary,
            onChanged: enabled ? onChanged : null,
          ),
        ],
      ),
    );
  }
}
