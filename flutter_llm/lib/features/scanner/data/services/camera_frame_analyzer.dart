import 'dart:io';
import 'dart:math' as math;

import 'package:camera/camera.dart';
import 'package:flutter/services.dart';
import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';

enum FramingGuidance {
  searching,
  moveLeft,
  moveRight,
  moveUp,
  moveDown,
  moveCloser,
  moveFarther,
  perfect,
}

class FrameAnalysis {
  const FrameAnalysis({
    required this.guidance,
    required this.luminance,
    required this.coverage,
    this.unionBox,
  });

  final FramingGuidance guidance;
  final double luminance;
  final double coverage;
  final Rect? unionBox;

  bool get isDark => luminance < 40;
  bool get isReady => guidance == FramingGuidance.perfect;
}

/// Converte frames da câmera e avalia enquadramento via OCR on-device.
class CameraFrameAnalyzer {
  CameraFrameAnalyzer({
    TextRecognizer? recognizer,
  }) : _recognizer = recognizer ?? TextRecognizer(script: TextRecognitionScript.latin);

  final TextRecognizer _recognizer;
  bool _busy = false;

  static const _edgeMargin = 0.06;
  static const _minCoverage = 0.30;
  static const _maxCoverage = 0.85;

  Future<FrameAnalysis?> analyze({
    required CameraImage image,
    required CameraDescription camera,
    required DeviceOrientation deviceOrientation,
  }) async {
    if (_busy) return null;
    _busy = true;
    try {
      final luminance = _averageLuminance(image);
      final input = _toInputImage(
        image: image,
        camera: camera,
        deviceOrientation: deviceOrientation,
      );
      if (input == null) {
        return FrameAnalysis(
          guidance: FramingGuidance.searching,
          luminance: luminance,
          coverage: 0,
        );
      }

      final recognized = await _recognizer.processImage(input);
      final union = _unionOfTextBoxes(recognized);
      if (union == null || union.isEmpty) {
        return FrameAnalysis(
          guidance: FramingGuidance.searching,
          luminance: luminance,
          coverage: 0,
        );
      }

      final w = image.width.toDouble();
      final h = image.height.toDouble();
      final coverage = (union.width * union.height) / (w * h);
      final guidance = _guidanceFor(union, w, h, coverage);

      return FrameAnalysis(
        guidance: guidance,
        luminance: luminance,
        coverage: coverage,
        unionBox: union,
      );
    } finally {
      _busy = false;
    }
  }

  FramingGuidance _guidanceFor(Rect box, double w, double h, double coverage) {
    final leftLimit = w * _edgeMargin;
    final rightLimit = w * (1 - _edgeMargin);
    final topLimit = h * _edgeMargin;
    final bottomLimit = h * (1 - _edgeMargin);

    final clippedLeft = box.left < leftLimit;
    final clippedRight = box.right > rightLimit;
    final clippedTop = box.top < topLimit;
    final clippedBottom = box.bottom > bottomLimit;

    // Prioriza o lado mais cortado (maior overflow).
    if (clippedLeft || clippedRight || clippedTop || clippedBottom) {
      final overflowLeft = math.max(0.0, leftLimit - box.left);
      final overflowRight = math.max(0.0, box.right - rightLimit);
      final overflowTop = math.max(0.0, topLimit - box.top);
      final overflowBottom = math.max(0.0, box.bottom - bottomLimit);
      final maxOverflow = [
        overflowLeft,
        overflowRight,
        overflowTop,
        overflowBottom,
      ].reduce(math.max);

      if (maxOverflow == overflowLeft) return FramingGuidance.moveLeft;
      if (maxOverflow == overflowRight) return FramingGuidance.moveRight;
      if (maxOverflow == overflowTop) return FramingGuidance.moveUp;
      return FramingGuidance.moveDown;
    }

    if (coverage < _minCoverage) return FramingGuidance.moveCloser;
    if (coverage > _maxCoverage) return FramingGuidance.moveFarther;

    final cx = box.center.dx / w;
    final cy = box.center.dy / h;
    if (cx < 0.38) return FramingGuidance.moveLeft;
    if (cx > 0.62) return FramingGuidance.moveRight;
    if (cy < 0.38) return FramingGuidance.moveUp;
    if (cy > 0.62) return FramingGuidance.moveDown;

    return FramingGuidance.perfect;
  }

  Rect? _unionOfTextBoxes(RecognizedText recognized) {
    Rect? union;
    for (final block in recognized.blocks) {
      final rect = block.boundingBox;
      union = union == null ? rect : union.expandToInclude(rect);
    }
    return union;
  }

  double _averageLuminance(CameraImage image) {
    final plane = image.planes.first;
    final bytes = plane.bytes;
    if (bytes.isEmpty) return 0;
    // Amostra 1 a cada 16 pixels para manter o stream leve.
    var sum = 0;
    var count = 0;
    for (var i = 0; i < bytes.length; i += 16) {
      sum += bytes[i];
      count++;
    }
    return count == 0 ? 0 : sum / count;
  }

  InputImage? _toInputImage({
    required CameraImage image,
    required CameraDescription camera,
    required DeviceOrientation deviceOrientation,
  }) {
    final rotation = _rotation(
      camera: camera,
      deviceOrientation: deviceOrientation,
    );
    if (rotation == null) return null;

    final format = InputImageFormatValue.fromRawValue(image.format.raw);
    if (Platform.isIOS) {
      if (format != InputImageFormat.bgra8888) return null;
      final plane = image.planes.first;
      return InputImage.fromBytes(
        bytes: plane.bytes,
        metadata: InputImageMetadata(
          size: Size(image.width.toDouble(), image.height.toDouble()),
          rotation: rotation,
          format: InputImageFormat.bgra8888,
          bytesPerRow: plane.bytesPerRow,
        ),
      );
    }

    // Android: converte YUV420 → NV21 (formato aceito pelo ML Kit).
    final nv21 = _yuv420ToNv21(image);
    return InputImage.fromBytes(
      bytes: nv21,
      metadata: InputImageMetadata(
        size: Size(image.width.toDouble(), image.height.toDouble()),
        rotation: rotation,
        format: InputImageFormat.nv21,
        bytesPerRow: image.width,
      ),
    );
  }

  InputImageRotation? _rotation({
    required CameraDescription camera,
    required DeviceOrientation deviceOrientation,
  }) {
    final orientations = <DeviceOrientation, int>{
      DeviceOrientation.portraitUp: 0,
      DeviceOrientation.landscapeLeft: 90,
      DeviceOrientation.portraitDown: 180,
      DeviceOrientation.landscapeRight: 270,
    };

    final sensor = camera.sensorOrientation;
    var compensation = orientations[deviceOrientation];
    if (compensation == null) return null;

    if (camera.lensDirection == CameraLensDirection.front) {
      compensation = (sensor + compensation) % 360;
    } else {
      compensation = (sensor - compensation + 360) % 360;
    }
    return InputImageRotationValue.fromRawValue(compensation);
  }

  Uint8List _yuv420ToNv21(CameraImage image) {
    final width = image.width;
    final height = image.height;
    final yPlane = image.planes[0];
    final uPlane = image.planes[1];
    final vPlane = image.planes[2];

    final ySize = width * height;
    final uvSize = width * height ~/ 2;
    final out = Uint8List(ySize + uvSize);

    var outIndex = 0;
    for (var row = 0; row < height; row++) {
      final rowStart = row * yPlane.bytesPerRow;
      out.setRange(
        outIndex,
        outIndex + width,
        yPlane.bytes,
        rowStart,
      );
      outIndex += width;
    }

    final uvRowStride = uPlane.bytesPerRow;
    final uvPixelStride = uPlane.bytesPerPixel ?? 1;
    final vPixelStride = vPlane.bytesPerPixel ?? 1;

    for (var row = 0; row < height ~/ 2; row++) {
      for (var col = 0; col < width ~/ 2; col++) {
        final uvIndex = row * uvRowStride + col * uvPixelStride;
        final vIndex = row * vPlane.bytesPerRow + col * vPixelStride;
        out[outIndex++] = vPlane.bytes[vIndex];
        out[outIndex++] = uPlane.bytes[uvIndex];
      }
    }
    return out;
  }

  Future<void> dispose() async {
    await _recognizer.close();
  }
}

extension FramingGuidanceSpeech on FramingGuidance {
  String get speech {
    switch (this) {
      case FramingGuidance.searching:
        return 'Procure os blocos na frente da câmera.';
      case FramingGuidance.moveLeft:
        return 'Mova o celular para a esquerda.';
      case FramingGuidance.moveRight:
        return 'Mova o celular para a direita.';
      case FramingGuidance.moveUp:
        return 'Mova o celular para cima.';
      case FramingGuidance.moveDown:
        return 'Mova o celular para baixo.';
      case FramingGuidance.moveCloser:
        return 'Aproxime o celular dos blocos.';
      case FramingGuidance.moveFarther:
        return 'Afaste o celular dos blocos.';
      case FramingGuidance.perfect:
        return 'Perfeito! Capturando foto...';
    }
  }
}
