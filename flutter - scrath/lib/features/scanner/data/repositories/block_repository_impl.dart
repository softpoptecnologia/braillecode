import 'dart:typed_data';
import 'package:brillecode/core/errors/failures.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/repositories/block_repository.dart';
import 'package:brillecode/features/scanner/data/services/vision_service.dart';
import 'package:dartz/dartz.dart';

class BlockRepositoryImpl implements BlockRepository {
  BlockRepositoryImpl(this._visionService);

  final VisionService _visionService;

  @override
  Future<Either<Failure, List<Block>>> detectBlocks(Uint8List imageBytes) async {
    try {
      print('BlockRepositoryImpl: Iniciando detecção de blocos...');
      final blocks = await _visionService.detectBlocks(imageBytes);
      print('BlockRepositoryImpl: Blocos detectados: ${blocks.length}');
      return Right(blocks);
    } on VisionFailure catch (e) {
      print('BlockRepositoryImpl: VisionFailure: ${e.message}');
      return Left(e);
    } catch (e, stackTrace) {
      print('BlockRepositoryImpl: Erro inesperado: $e');
      print('Stack trace: $stackTrace');
      return Left(VisionFailure('Erro inesperado: ${e.toString()}'));
    }
  }
}

