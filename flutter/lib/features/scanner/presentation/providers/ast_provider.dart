import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/scanner/domain/usecases/parse_blocks_to_ast_usecase.dart';
import 'package:brillecode/features/scanner/data/repositories/ast_repository_impl.dart';

final astRepositoryProvider = Provider<ASTRepositoryImpl>((ref) {
  return ASTRepositoryImpl();
});

final parseBlocksToASTUseCaseProvider = Provider<ParseBlocksToASTUseCase>((ref) {
  return ParseBlocksToASTUseCase(ref.watch(astRepositoryProvider));
});

final astStateProvider = StateNotifierProvider<ASTNotifier, ASTState>((ref) {
  return ASTNotifier(ref.watch(parseBlocksToASTUseCaseProvider));
});

class ASTNotifier extends StateNotifier<ASTState> {
  ASTNotifier(this._parseBlocksToASTUseCase) : super(const ASTState.initial());

  final ParseBlocksToASTUseCase _parseBlocksToASTUseCase;

  Future<void> parseBlocks(List<Block> blocks) async {
    state = const ASTState.loading();

    final result = await _parseBlocksToASTUseCase(blocks);

    result.fold(
      (failure) => state = ASTState.error(failure.message),
      (ast) => state = ASTState.success(ast),
    );
  }

  void reset() {
    state = const ASTState.initial();
  }
}

class ASTState {
  const ASTState({
    required this.isLoading,
    required this.ast,
    this.error,
  });

  const ASTState.initial()
      : isLoading = false,
        ast = const [],
        error = null;

  const ASTState.loading()
      : isLoading = true,
        ast = const [],
        error = null;

  const ASTState.success(this.ast)
      : isLoading = false,
        error = null;

  const ASTState.error(this.error)
      : isLoading = false,
        ast = const [];

  final bool isLoading;
  final List<ASTNode> ast;
  final String? error;
}



