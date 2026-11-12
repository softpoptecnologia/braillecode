import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:brillecode/features/scanner/domain/repositories/ast_repository.dart';
import 'package:dartz/dartz.dart';

class ParseBlocksToASTUseCase {
  ParseBlocksToASTUseCase(this._repository);

  final ASTRepository _repository;

  Future<Either<Failure, List<ASTNode>>> call(List<Block> blocks) async {
    return await _repository.parseBlocksToAST(blocks);
  }
}



