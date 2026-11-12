import 'dart:typed_data';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/usecases/detect_blocks_usecase.dart';
import 'package:brillecode/features/scanner/data/repositories/block_repository_impl.dart';
import 'package:brillecode/features/scanner/data/services/vision_service.dart';

final visionServiceProvider = Provider<VisionService>((ref) {
  return VisionService();
});

final blockRepositoryProvider = Provider<BlockRepositoryImpl>((ref) {
  return BlockRepositoryImpl(ref.watch(visionServiceProvider));
});

final detectBlocksUseCaseProvider = Provider<DetectBlocksUseCase>((ref) {
  return DetectBlocksUseCase(ref.watch(blockRepositoryProvider));
});

final scannerStateProvider =
    StateNotifierProvider<ScannerNotifier, ScannerState>((ref) {
  return ScannerNotifier(
    ref.watch(detectBlocksUseCaseProvider),
    ref.watch(visionServiceProvider),
  );
});

class ScannerNotifier extends StateNotifier<ScannerState> {
  ScannerNotifier(this._detectBlocksUseCase, this._visionService)
      : super(const ScannerState.initial());

  final DetectBlocksUseCase _detectBlocksUseCase;
  final VisionService _visionService;

  Future<void> detectBlocks(Uint8List imageBytes) async {
    print('ScannerNotifier: detectBlocks chamado');
    state = const ScannerState.loading();

    final result = await _detectBlocksUseCase(imageBytes);

    result.fold(
      (failure) {
        state = ScannerState.error(
          failure.message,
          rawOcrLines: _visionService.lastRawOcrLines,
        );
      },
      (blocks) {
        state = ScannerState.success(
          blocks,
          rawOcrLines: _visionService.lastRawOcrLines,
        );
      },
    );
  }

  void reset() {
    state = const ScannerState.initial();
  }
}

class ScannerState {
  const ScannerState({
    required this.isLoading,
    required this.blocks,
    this.error,
    this.rawOcrLines = const [],
  });

  const ScannerState.initial()
      : isLoading = false,
        blocks = const [],
        error = null,
        rawOcrLines = const [];

  const ScannerState.loading()
      : isLoading = true,
        blocks = const [],
        error = null,
        rawOcrLines = const [];

  const ScannerState.success(this.blocks, {this.rawOcrLines = const []})
      : isLoading = false,
        error = null;

  const ScannerState.error(this.error, {this.rawOcrLines = const []})
      : isLoading = false,
        blocks = const [];

  final bool isLoading;
  final List<Block> blocks;
  final String? error;
  final List<String> rawOcrLines;
}
