import 'dart:async';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:brillecode/core/theme.dart';
import 'package:brillecode/features/scanner/data/services/audio_guidance_service.dart';
import 'package:brillecode/features/scanner/data/services/camera_frame_analyzer.dart';
import 'package:brillecode/features/scanner/presentation/pages/result_page.dart';

/// Captura acessível com orientação por áudio/vibração e auto-foto.
class CaptureScreen extends StatefulWidget {
  const CaptureScreen({super.key});

  @override
  State<CaptureScreen> createState() => _CaptureScreenState();
}

class _CaptureScreenState extends State<CaptureScreen>
    with WidgetsBindingObserver {
  final AudioGuidanceService _audio = AudioGuidanceService();
  final CameraFrameAnalyzer _analyzer = CameraFrameAnalyzer();

  CameraController? _controller;
  CameraDescription? _camera;
  final DeviceOrientation _deviceOrientation = DeviceOrientation.portraitUp;

  bool _initializing = true;
  bool _permissionDenied = false;
  bool _streamRunning = false;
  bool _capturing = false;
  bool _torchOn = false;
  bool _announcedDark = false;

  String _statusLabel = 'Inicializando câmera...';
  DateTime? _stableSince;
  FramingGuidance? _lastGuidance;

  static const _stabilityHold = Duration(milliseconds: 1500);

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _bootstrap();
  }

  Future<void> _bootstrap() async {
    await _audio.init();
    await _initCamera();
  }

  bool _isPermissionError(CameraException e) {
    final code = e.code.toLowerCase();
    return code.contains('access') ||
        code.contains('permission') ||
        code.contains('denied') ||
        code == 'cameraaccessdenied' ||
        code == 'cameraaccessdeniedwithoutprompt' ||
        code == 'camerapermissiondenied';
  }

  Future<void> _markPermissionDenied() async {
    if (!mounted) return;
    setState(() {
      _initializing = false;
      _permissionDenied = true;
      _statusLabel = 'Permissão de câmera negada.';
    });
    await _audio.speakNow(
      'Permissão de câmera negada. Ative a câmera nas configurações do aparelho.',
    );
  }

  Future<void> _initCamera() async {
    try {
      final cameras = await availableCameras();
      if (cameras.isEmpty) {
        throw StateError('Nenhuma câmera disponível neste dispositivo.');
      }

      final back = cameras.firstWhere(
        (c) => c.lensDirection == CameraLensDirection.back,
        orElse: () => cameras.first,
      );
      _camera = back;

      final controller = CameraController(
        back,
        ResolutionPreset.high,
        enableAudio: false,
        imageFormatGroup: ImageFormatGroup.yuv420,
      );
      _controller = controller;
      await controller.initialize();
      await controller.lockCaptureOrientation(DeviceOrientation.portraitUp);

      if (!mounted) return;
      setState(() {
        _initializing = false;
        _statusLabel = 'Aponte para os blocos.';
      });
      await _audio.speakNow(
        'Câmera pronta. Aponte para os blocos. Vou orientar o enquadramento.',
      );
      await _startStream();
    } on CameraException catch (e) {
      if (_isPermissionError(e)) {
        await _markPermissionDenied();
        return;
      }
      if (!mounted) return;
      setState(() {
        _initializing = false;
        _statusLabel = 'Não foi possível abrir a câmera.';
      });
      await _audio.speakNow(
        'Não foi possível abrir a câmera. Verifique a permissão e tente de novo.',
      );
    } catch (e) {
      final msg = e.toString().toLowerCase();
      if (msg.contains('permission') || msg.contains('denied')) {
        await _markPermissionDenied();
        return;
      }
      if (!mounted) return;
      setState(() {
        _initializing = false;
        _statusLabel = 'Não foi possível iniciar a câmera.';
      });
      await _audio.speakNow('Erro ao iniciar a câmera.');
    }
  }

  Future<void> _startStream() async {
    final controller = _controller;
    if (controller == null || !controller.value.isInitialized) return;
    if (_streamRunning || _capturing) return;
    try {
      await controller.startImageStream(_onCameraImage);
      _streamRunning = true;
    } catch (e) {
      if (!mounted) return;
      setState(() => _statusLabel = 'A câmera parou. Tente abrir de novo.');
    }
  }

  Future<void> _stopStream() async {
    final controller = _controller;
    if (controller == null || !_streamRunning) return;
    try {
      await controller.stopImageStream();
    } catch (_) {}
    _streamRunning = false;
  }

  Future<void> _onCameraImage(CameraImage image) async {
    if (_capturing || !mounted) return;
    final camera = _camera;
    final controller = _controller;
    if (camera == null || controller == null) return;

    final analysis = await _analyzer.analyze(
      image: image,
      camera: camera,
      deviceOrientation: _deviceOrientation,
    );
    if (analysis == null || !mounted || _capturing) return;

    await _handleLuminance(analysis, controller);
    await _handleFraming(analysis);
  }

  Future<void> _handleLuminance(
    FrameAnalysis analysis,
    CameraController controller,
  ) async {
    if (!analysis.isDark) {
      _announcedDark = false;
      return;
    }
    if (_torchOn) return;
    try {
      await controller.setFlashMode(FlashMode.torch);
      _torchOn = true;
      if (!_announcedDark) {
        _announcedDark = true;
        await _audio.guide('Ambiente escuro, ligando a lanterna.');
      }
    } catch (_) {
      if (!_announcedDark) {
        _announcedDark = true;
        await _audio.guide('Ambiente escuro. Melhore a iluminação.');
      }
    }
  }

  Future<void> _handleFraming(FrameAnalysis analysis) async {
    final guidance = analysis.guidance;
    _lastGuidance = guidance;

    if (!mounted) return;
    setState(() {
      _statusLabel = _labelFor(guidance);
    });

    if (!analysis.isReady) {
      _stableSince = null;
      await _audio.guide(guidance.speech);
      return;
    }

    _stableSince ??= DateTime.now();
    final held = DateTime.now().difference(_stableSince!);
    if (held < _stabilityHold) {
      return;
    }

    await _autoCapture();
  }

  String _labelFor(FramingGuidance g) {
    switch (g) {
      case FramingGuidance.perfect:
        return 'Enquadramento bom. Segure firme…';
      case FramingGuidance.searching:
        return 'Procurando os blocos…';
      default:
        return g.speech;
    }
  }

  Future<void> _autoCapture() async {
    if (_capturing) return;
    _capturing = true;
    try {
      await _audio.doublePulse();
      await _audio.speakNow('Perfeito! Capturando foto...');
      if (mounted) {
        setState(() => _statusLabel = 'Capturando foto...');
      }

      await _stopStream();
      final controller = _controller;
      if (controller == null || !controller.value.isInitialized) {
        throw StateError('Câmera indisponível no momento da captura.');
      }

      if (_torchOn) {
        try {
          await controller.setFlashMode(FlashMode.off);
        } catch (_) {}
        _torchOn = false;
      }

      final shot = await controller.takePicture();
      final bytes = await shot.readAsBytes();
      if (!mounted) return;

      await Navigator.of(context).pushReplacement(
        MaterialPageRoute(
          builder: (_) => ResultPage(imageBytes: bytes),
        ),
      );
    } catch (e) {
      _capturing = false;
      _stableSince = null;
      if (!mounted) return;
      setState(() => _statusLabel = 'Falha na captura. Tente de novo.');
      await _audio.speakNow('Falha na captura. Vamos tentar novamente.');
      await _startStream();
    }
  }

  Future<void> _manualCapture() async {
    if (_capturing) return;
    _stableSince = DateTime.now().subtract(_stabilityHold);
    await _autoCapture();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    final controller = _controller;
    if (controller == null || !controller.value.isInitialized) return;

    if (state == AppLifecycleState.inactive ||
        state == AppLifecycleState.paused) {
      _stopStream();
      controller.dispose();
      _controller = null;
      _streamRunning = false;
    } else if (state == AppLifecycleState.resumed && !_capturing) {
      _initCamera();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    unawaited(_stopStream());
    unawaited(_audio.dispose());
    unawaited(_analyzer.dispose());
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      appBar: AppBar(
        title: const Text('Captura guiada'),
        backgroundColor: Colors.black,
      ),
      body: _buildBody(),
    );
  }

  Widget _buildBody() {
    if (_permissionDenied) {
      return _MessagePane(
        title: 'Câmera bloqueada',
        message:
            'Conceda permissão de câmera nas configurações do sistema para digitalizar os blocos.',
        actionLabel: 'Tentar de novo',
        onAction: () {
          setState(() {
            _permissionDenied = false;
            _initializing = true;
            _statusLabel = 'Inicializando câmera...';
          });
          _initCamera();
        },
      );
    }

    if (_initializing || _controller == null || !_controller!.value.isInitialized) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const CircularProgressIndicator(color: BrilleTheme.primary),
            const SizedBox(height: 16),
            Text(
              _statusLabel,
              style: const TextStyle(color: Colors.white70),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      );
    }

    final previewSize = _controller!.value.previewSize;
    return Stack(
      fit: StackFit.expand,
      children: [
        if (previewSize != null)
          FittedBox(
            fit: BoxFit.cover,
            child: SizedBox(
              width: previewSize.height,
              height: previewSize.width,
              child: CameraPreview(_controller!),
            ),
          )
        else
          CameraPreview(_controller!),
        Positioned(
          left: 24,
          right: 24,
          top: 24,
          bottom: 24,
          child: IgnorePointer(
            child: DecoratedBox(
              decoration: BoxDecoration(
                border: Border.all(
                  color: _lastGuidance == FramingGuidance.perfect
                      ? BrilleTheme.primary
                      : Colors.white54,
                  width: 3,
                ),
                borderRadius: BorderRadius.circular(16),
              ),
            ),
          ),
        ),
        Positioned(
          left: 16,
          right: 16,
          bottom: 28,
          child: Column(
            children: [
              Semantics(
                liveRegion: true,
                child: Container(
                  width: double.infinity,
                  padding: const EdgeInsets.symmetric(
                    horizontal: 16,
                    vertical: 12,
                  ),
                  decoration: BoxDecoration(
                    color: Colors.black.withValues(alpha: 0.72),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    _statusLabel,
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 16),
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  FloatingActionButton.extended(
                    heroTag: 'manual-capture',
                    onPressed: _capturing ? null : _manualCapture,
                    backgroundColor: Colors.white,
                    foregroundColor: Colors.black,
                    icon: const Icon(Icons.camera_alt),
                    label: const Text('Capturar agora'),
                  ),
                ],
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _MessagePane extends StatelessWidget {
  const _MessagePane({
    required this.title,
    required this.message,
    required this.actionLabel,
    required this.onAction,
  });

  final String title;
  final String message;
  final String actionLabel;
  final VoidCallback onAction;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Icon(Icons.no_photography, color: Colors.white70, size: 56),
          const SizedBox(height: 16),
          Text(
            title,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 20,
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            message,
            textAlign: TextAlign.center,
            style: const TextStyle(color: Colors.white70, fontSize: 15),
          ),
          const SizedBox(height: 24),
          ElevatedButton(
            onPressed: onAction,
            child: Text(actionLabel),
          ),
        ],
      ),
    );
  }
}
