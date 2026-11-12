import 'package:equatable/equatable.dart';

abstract class Failure extends Equatable {
  const Failure(this.message);

  final String message;

  @override
  List<Object> get props => [message];
}

class VisionFailure extends Failure {
  const VisionFailure(super.message);
}

class ParsingFailure extends Failure {
  const ParsingFailure(super.message);
}

class CodeGenerationFailure extends Failure {
  const CodeGenerationFailure(super.message);
}



