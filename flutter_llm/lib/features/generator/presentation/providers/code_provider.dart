import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/generator/domain/usecases/generate_python_code_usecase.dart';
import 'package:brillecode/features/generator/data/repositories/code_repository_impl.dart';

final codeRepositoryProvider = Provider<CodeRepositoryImpl>((ref) {
  return CodeRepositoryImpl();
});

final generatePythonCodeUseCaseProvider = Provider<GeneratePythonCodeUseCase>((ref) {
  return GeneratePythonCodeUseCase(ref.watch(codeRepositoryProvider));
});

final codeStateProvider = StateNotifierProvider<CodeNotifier, CodeState>((ref) {
  return CodeNotifier(ref.watch(generatePythonCodeUseCaseProvider));
});

class CodeNotifier extends StateNotifier<CodeState> {
  CodeNotifier(this._generatePythonCodeUseCase) : super(const CodeState.initial());

  final GeneratePythonCodeUseCase _generatePythonCodeUseCase;

  Future<void> generateCode(List<ASTNode> ast) async {
    state = const CodeState.loading();

    final result = await _generatePythonCodeUseCase(ast);

    result.fold(
      (failure) => state = CodeState.error(failure.message),
      (code) => state = CodeState.success(code),
    );
  }

  void reset() {
    state = const CodeState.initial();
  }
}

class CodeState {
  const CodeState({
    required this.isLoading,
    this.code,
    this.error,
  });

  const CodeState.initial()
      : isLoading = false,
        code = null,
        error = null;

  const CodeState.loading()
      : isLoading = true,
        code = null,
        error = null;

  const CodeState.success(this.code)
      : isLoading = false,
        error = null;

  const CodeState.error(this.error)
      : isLoading = false,
        code = null;

  final bool isLoading;
  final String? code;
  final String? error;
}



