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
      print('\n═══════════════════════════════════════════════════════');
      print('🚀 INICIANDO DETECÇÃO DE BLOCOS');
      print('═══════════════════════════════════════════════════════\n');
      
      final blocks = await _visionService.detectBlocks(imageBytes);
      
      print('\n═══════════════════════════════════════════════════════');
      print('✅ DETECÇÃO CONCLUÍDA');
      print('═══════════════════════════════════════════════════════');
      print('📊 Total de blocos detectados: ${blocks.length}\n');
      
      return Right(blocks);
    } on VisionFailure catch (e) {
      print('\n❌ ERRO NA DETECÇÃO: ${e.message}\n');
      return Left(e);
    } catch (e, stackTrace) {
      print('\n❌ ERRO INESPERADO: $e');
      print('Stack trace: $stackTrace\n');
      return Left(VisionFailure('Erro inesperado: ${e.toString()}'));
    }
  }
}

