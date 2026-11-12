import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/generator/domain/repositories/code_repository.dart';
import 'package:dartz/dartz.dart';

class GeneratePythonCodeUseCase {
  GeneratePythonCodeUseCase(this._repository);

  final CodeRepository _repository;

  Future<Either<Failure, String>> call(List<ASTNode> ast) async {
    return await _repository.generatePythonCode(ast);
  }
}



