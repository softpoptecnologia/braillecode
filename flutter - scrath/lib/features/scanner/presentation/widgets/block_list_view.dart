import 'package:flutter/material.dart';
import 'package:brillecode/features/scanner/domain/entities/block.dart';
import 'package:brillecode/features/scanner/domain/entities/block_type.dart';

class BlockListView extends StatelessWidget {
  const BlockListView({
    super.key,
    required this.blocks,
  });

  final List<Block> blocks;

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: blocks.length,
      itemBuilder: (context, index) {
        final block = blocks[index];
        return Card(
          margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          child: ListTile(
            leading: CircleAvatar(
              backgroundColor: _getBlockColor(block.type),
              child: Text(
                '${index + 1}',
                style: const TextStyle(color: Colors.white),
              ),
            ),
            title: Text(
              block.type.label.toUpperCase(),
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            subtitle: block.parameters.isNotEmpty
                ? Text(
                    block.parameters
                        .map((p) => '${p.name}${p.operator ?? ''}${p.value ?? ''}')
                        .join(' '),
                  )
                : null,
            trailing: Icon(
              _getBlockIcon(block.type),
              color: _getBlockColor(block.type),
            ),
          ),
        );
      },
    );
  }

  Color _getBlockColor(BlockType type) {
    switch (type) {
      case BlockType.start:
        return Colors.green;
      case BlockType.assignment:
        return Colors.blue;
      case BlockType.conditional:
        return Colors.orange;
      case BlockType.condition:
        return Colors.purple;
      case BlockType.output:
        return Colors.red;
      case BlockType.elseBlock:
        return Colors.teal;
      case BlockType.end:
        return Colors.grey;
    }
  }

  IconData _getBlockIcon(BlockType type) {
    switch (type) {
      case BlockType.start:
        return Icons.play_arrow;
      case BlockType.assignment:
        return Icons.assignment;
      case BlockType.conditional:
        return Icons.code;
      case BlockType.condition:
        return Icons.compare_arrows;
      case BlockType.output:
        return Icons.print;
      case BlockType.elseBlock:
        return Icons.alt_route;
      case BlockType.end:
        return Icons.stop;
    }
  }
}



