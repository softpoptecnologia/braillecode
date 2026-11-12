import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/ast_node.dart';
import 'package:dartz/dartz.dart';

abstract class CodeRepository {
  Future<Either<Failure, String>> generatePythonCode(List<ASTNode> ast);
}



