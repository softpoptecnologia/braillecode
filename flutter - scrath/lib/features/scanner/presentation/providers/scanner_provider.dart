import 'dart:typed_data';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/errors/failures.dart';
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

final scannerStateProvider = StateNotifierProvider<ScannerNotifier, ScannerState>((ref) {
  return ScannerNotifier(ref.watch(detectBlocksUseCaseProvider));
});

class ScannerNotifier extends StateNotifier<ScannerState> {
  ScannerNotifier(this._detectBlocksUseCase) : super(const ScannerState.initial());

  final DetectBlocksUseCase _detectBlocksUseCase;

  Future<void> detectBlocks(Uint8List imageBytes) async {
    print('ScannerNotifier: detectBlocks chamado');
    state = const ScannerState.loading();
    print('ScannerNotifier: Estado definido como loading');

    final result = await _detectBlocksUseCase(imageBytes);
    print('ScannerNotifier: Resultado recebido');

    result.fold(
      (failure) {
        print('ScannerNotifier: Erro: ${failure.message}');
        state = ScannerState.error(failure.message);
      },
      (blocks) {
        print('ScannerNotifier: Sucesso! ${blocks.length} blocos');
        state = ScannerState.success(blocks);
      },
    );
    print('ScannerNotifier: Estado atualizado');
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
  });

  const ScannerState.initial()
      : isLoading = false,
        blocks = const [],
        error = null;

  const ScannerState.loading()
      : isLoading = true,
        blocks = const [],
        error = null;

  const ScannerState.success(this.blocks)
      : isLoading = false,
        error = null;

  const ScannerState.error(this.error)
      : isLoading = false,
        blocks = const [];

  final bool isLoading;
  final List<Block> blocks;
  final String? error;
}

