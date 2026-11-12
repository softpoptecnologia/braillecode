import 'dart:typed_data';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/repositories/block_repository.dart';
import 'package:dartz/dartz.dart';

class DetectBlocksUseCase {
  DetectBlocksUseCase(this._repository);

  final BlockRepository _repository;

  Future<Either<Failure, List<Block>>> call(Uint8List imageBytes) async {
    return await _repository.detectBlocks(imageBytes);
  }
}



