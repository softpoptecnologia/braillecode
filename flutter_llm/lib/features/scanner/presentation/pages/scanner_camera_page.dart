import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:camera/camera.dart';
import 'package:brillecode/features/scanner/presentation/providers/scanner_provider.dart';
import 'package:brillecode/features/scanner/presentation/pages/result_page.dart';

class ScannerCameraPage extends ConsumerStatefulWidget {
  const ScannerCameraPage({super.key});

  @override
  ConsumerState<ScannerCameraPage> createState() => _ScannerCameraPageState();
}

class _ScannerCameraPageState extends ConsumerState<ScannerCameraPage> {
  CameraController? _controller;
  List<CameraDescription>? _cameras;
  bool _isInitialized = false;

  @override
  void initState() {
    super.initState();
    _initializeCamera();
  }

  Future<void> _initializeCamera() async {
    try {
      _cameras = await availableCameras();
      if (_cameras != null && _cameras!.isNotEmpty) {
        _controller = CameraController(
          _cameras![0],
          ResolutionPreset.high,
        );

        await _controller!.initialize();
        if (mounted) {
          setState(() {
            _isInitialized = true;
          });
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Erro ao inicializar câmera: $e')),
        );
      }
    }
  }

  Future<void> _takePicture() async {
    if (_controller == null || !_controller!.value.isInitialized) {
      return;
    }

    try {
      print('ScannerCameraPage: Tirando foto...');
      final image = await _controller!.takePicture();
      print('ScannerCameraPage: Foto tirada: ${image.path}');
      
      final imageBytes = await image.readAsBytes();
      print('ScannerCameraPage: Imagem carregada: ${imageBytes.length} bytes');

      // Navega para a página de resultado
      if (mounted) {
        print('ScannerCameraPage: Navegando para ResultPage...');
        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => ResultPage(imageBytes: imageBytes),
          ),
        );
        print('ScannerCameraPage: Navegação concluída');
      }
    } catch (e, stackTrace) {
      print('ScannerCameraPage: ERRO ao capturar: $e');
      print('Stack trace: $stackTrace');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Erro ao capturar imagem: $e')),
        );
      }
    }
  }

  @override
  void dispose() {
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Capturar Blocos'),
      ),
      body: _isInitialized && _controller != null
          ? Stack(
              children: [
                CameraPreview(_controller!),
                Positioned(
                  bottom: 32,
                  left: 0,
                  right: 0,
                  child: Center(
                    child: FloatingActionButton(
                      onPressed: _takePicture,
                      backgroundColor: Colors.white,
                      child: const Icon(
                        Icons.camera,
                        color: Colors.black,
                      ),
                    ),
                  ),
                ),
              ],
            )
          : const Center(
              child: CircularProgressIndicator(),
            ),
    );
  }
}

