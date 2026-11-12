import 'package:flutter/material.dart';
import 'package:brillecode/core/theme.dart';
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
        final color = _getBlockColor(block.type);
        return Container(
          margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: BrilleTheme.surface,
            borderRadius: BorderRadius.circular(14),
            border: Border.all(color: color.withValues(alpha: 0.45)),
          ),
          child: Row(
            children: [
              CircleAvatar(
                backgroundColor: color.withValues(alpha: 0.2),
                foregroundColor: color,
                child: Text(
                  '${index + 1}',
                  style: const TextStyle(fontWeight: FontWeight.bold),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      block.type.label,
                      style: TextStyle(
                        color: color,
                        fontWeight: FontWeight.bold,
                        fontSize: 13,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      block.identifiedExpression,
                      style: const TextStyle(
                        fontFamily: 'monospace',
                        fontSize: 16,
                        fontWeight: FontWeight.w600,
                        color: BrilleTheme.text,
                      ),
                    ),
                  ],
                ),
              ),
              Icon(_getBlockIcon(block.type), color: color),
            ],
          ),
        );
      },
    );
  }

  Color _getBlockColor(BlockType type) {
    switch (type) {
      case BlockType.start:
        return Colors.greenAccent;
      case BlockType.assignment:
        return const Color(0xFF38BDF8);
      case BlockType.conditional:
        return const Color(0xFFFBBF24);
      case BlockType.condition:
        return const Color(0xFFC084FC);
      case BlockType.output:
        return BrilleTheme.primary;
      case BlockType.elseBlock:
        return const Color(0xFF2DD4BF);
      case BlockType.end:
        return BrilleTheme.textMuted;
    }
  }

  IconData _getBlockIcon(BlockType type) {
    switch (type) {
      case BlockType.start:
        return Icons.play_arrow;
      case BlockType.assignment:
        return Icons.drive_file_rename_outline;
      case BlockType.conditional:
        return Icons.call_split;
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
