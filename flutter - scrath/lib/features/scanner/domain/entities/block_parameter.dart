import 'package:equatable/equatable.dart';

class BlockParameter extends Equatable {
  const BlockParameter({
    required this.name,
    this.value,
    this.operator,
  });

  final String name;
  final String? value;
  final String? operator;

  @override
  List<Object?> get props => [name, value, operator];
}



