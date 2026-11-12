import 'dart:typed_data';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:dartz/dartz.dart';

abstract class BlockRepository {
  Future<Either<Failure, List<Block>>> detectBlocks(Uint8List imageBytes);
}



