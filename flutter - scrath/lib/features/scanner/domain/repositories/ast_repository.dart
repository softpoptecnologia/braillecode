import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:dartz/dartz.dart';

abstract class ASTRepository {
  Future<Either<Failure, List<ASTNode>>> parseBlocksToAST(List<Block> blocks);
}



