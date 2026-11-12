import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:brillecode/features/scanner/presentation/providers/scanner_provider.dart';
import 'package:brillecode/features/scanner/presentation/providers/ast_provider.dart';
import 'package:brillecode/features/generator/presentation/providers/code_provider.dart';
import 'package:brillecode/features/scanner/presentation/widgets/block_list_view.dart';
import 'package:brillecode/features/generator/presentation/widgets/code_view.dart';

class ResultPage extends ConsumerStatefulWidget {
  const ResultPage({
    super.key,
    required this.imageBytes,
  });

  final Uint8List imageBytes;

  @override
  ConsumerState<ResultPage> createState() => _ResultPageState();
}

class _ResultPageState extends ConsumerState<ResultPage> {
  @override
  void initState() {
    super.initState();
    print('ResultPage: initState chamado');
    WidgetsBinding.instance.addPostFrameCallback((_) {
      print('ResultPage: PostFrameCallback executado, iniciando processamento...');
      _processImage();
    });
  }

  Future<void> _processImage() async {
    try {
      print('=== INICIANDO PROCESSAMENTO ===');
      print('Tamanho da imagem: ${widget.imageBytes.length} bytes');
      
      // Detecta blocos
      print('Chamando detectBlocks...');
      await ref.read(scannerStateProvider.notifier).detectBlocks(widget.imageBytes);
      print('detectBlocks concluído');

      final scannerState = ref.read(scannerStateProvider);
      print('Estado do scanner: isLoading=${scannerState.isLoading}, blocks=${scannerState.blocks.length}, error=${scannerState.error}');
      
      if (scannerState.error != null) {
        print('ERRO no scanner: ${scannerState.error}');
        // Se houver erro, mostra na tela
        return;
      }
      
      if (scannerState.blocks.isNotEmpty) {
        // Parseia para AST
        await ref.read(astStateProvider.notifier).parseBlocks(scannerState.blocks);

        final astState = ref.read(astStateProvider);
        
        if (astState.error != null) {
          // Se houver erro no parsing, mostra na tela
          return;
        }
        
        if (astState.ast.isNotEmpty) {
          // Gera código Python
          await ref.read(codeStateProvider.notifier).generateCode(astState.ast);
        }
      } else {
        // Nenhum bloco reconhecido
        if (mounted) {
          final message = kIsWeb
              ? '⚠️ OCR não funciona no navegador!\n\nO Google ML Kit só funciona em dispositivos móveis (Android/iOS).\n\nPara testar o reconhecimento, use o app em um celular ou tablet.'
              : 'Nenhum bloco foi reconhecido na imagem. Tente novamente com melhor iluminação.';
          
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(message),
              duration: const Duration(seconds: 6),
            ),
          );
        }
      }
    } catch (e, stackTrace) {
      // Trata erros não capturados
      print('ResultPage: ERRO não capturado: $e');
      print('Stack trace: $stackTrace');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Erro ao processar imagem: $e'),
            duration: const Duration(seconds: 4),
          ),
        );
      }
    }
  }

  Widget _buildTip(String icon, String text) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        children: [
          Text(icon, style: const TextStyle(fontSize: 20)),
          const SizedBox(width: 8),
          Expanded(child: Text(text)),
        ],
      ),
    );
  }

  void _copyCode() {
    final codeState = ref.read(codeStateProvider);
    if (codeState.code != null) {
      Clipboard.setData(ClipboardData(text: codeState.code!));
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Código copiado!')),
      );
    }
  }

  void _exportCode() {
    final codeState = ref.read(codeStateProvider);
    if (codeState.code != null) {
      // TODO: Implementar exportação para arquivo
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Funcionalidade de exportação em desenvolvimento')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final scannerState = ref.watch(scannerStateProvider);
    final astState = ref.watch(astStateProvider);
    final codeState = ref.watch(codeStateProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Resultado'),
        actions: [
          if (codeState.code != null)
            IconButton(
              icon: const Icon(Icons.copy),
              onPressed: _copyCode,
              tooltip: 'Copiar código',
            ),
          if (codeState.code != null)
            IconButton(
              icon: const Icon(Icons.download),
              onPressed: _exportCode,
              tooltip: 'Exportar código',
            ),
        ],
      ),
      body: scannerState.isLoading ||
              astState.isLoading ||
              codeState.isLoading
          ? const Center(child: CircularProgressIndicator())
          : scannerState.error != null ||
                  astState.error != null ||
                  codeState.error != null
              ? Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(
                        Icons.error_outline,
                        size: 64,
                        color: Colors.red,
                      ),
                      const SizedBox(height: 16),
                      Text(
                        scannerState.error ??
                            astState.error ??
                            codeState.error ??
                            'Erro desconhecido',
                        style: const TextStyle(fontSize: 16),
                      ),
                      const SizedBox(height: 24),
                      ElevatedButton(
                        onPressed: () {
                          Navigator.pop(context);
                        },
                        child: const Text('Voltar'),
                      ),
                    ],
                  ),
                )
              : scannerState.blocks.isEmpty && codeState.code == null
                  ? Center(
                      child: SingleChildScrollView(
                        padding: const EdgeInsets.all(24),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(
                              kIsWeb ? Icons.warning_amber : Icons.info_outline,
                              size: 64,
                              color: kIsWeb ? Colors.orange : Colors.blue,
                            ),
                            const SizedBox(height: 16),
                            Text(
                              kIsWeb ? '⚠️ OCR não funciona no navegador' : 'Nenhum bloco reconhecido',
                              style: const TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            const SizedBox(height: 16),
                            Card(
                              color: kIsWeb ? Colors.orange[50] : null,
                              child: Padding(
                                padding: const EdgeInsets.all(16),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: kIsWeb
                                      ? [
                                          const Text(
                                            'Limitação do Google ML Kit',
                                            style: TextStyle(
                                              fontWeight: FontWeight.bold,
                                              fontSize: 16,
                                            ),
                                          ),
                                          const SizedBox(height: 12),
                                          const Text(
                                            'O Google ML Kit (usado para reconhecimento de texto) não funciona no navegador. Ele só funciona em dispositivos móveis (Android/iOS).',
                                            style: TextStyle(fontSize: 14),
                                          ),
                                          const SizedBox(height: 16),
                                          const Text(
                                            'Para testar o reconhecimento:',
                                            style: TextStyle(
                                              fontWeight: FontWeight.bold,
                                              fontSize: 14,
                                            ),
                                          ),
                                          const SizedBox(height: 8),
                                          _buildTip('📱', 'Use o app em um celular ou tablet Android'),
                                          _buildTip('🍎', 'Ou em um dispositivo iOS'),
                                          _buildTip('🌐', 'No navegador, apenas a interface funciona'),
                                        ]
                                      : [
                                          const Text(
                                            'Dicas para melhor reconhecimento:',
                                            style: TextStyle(
                                              fontWeight: FontWeight.bold,
                                              fontSize: 16,
                                            ),
                                          ),
                                          const SizedBox(height: 12),
                                          _buildTip('📸', 'Use boa iluminação (luz natural ou branca)'),
                                          _buildTip('📐', 'Mantenha a câmera paralela aos blocos'),
                                          _buildTip('📏', 'Distância de 30-50cm dos blocos'),
                                          _buildTip('✍️', 'Certifique-se de que o texto está legível'),
                                          _buildTip('🎨', 'Use contraste alto (texto escuro em fundo claro)'),
                                        ],
                                ),
                              ),
                            ),
                            const SizedBox(height: 24),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                ElevatedButton.icon(
                                  onPressed: () {
                                    Navigator.pop(context);
                                  },
                                  icon: const Icon(Icons.camera_alt),
                                  label: const Text('Tentar Novamente'),
                                ),
                                const SizedBox(width: 16),
                                OutlinedButton.icon(
                                  onPressed: () {
                                    // Mostra informações de debug
                                    showDialog(
                                      context: context,
                                      builder: (context) => AlertDialog(
                                        title: const Text('Informações de Debug'),
                                        content: Text(
                                          'Estado do Scanner:\n'
                                          '- Blocos encontrados: ${scannerState.blocks.length}\n'
                                          '- Erro: ${scannerState.error ?? "Nenhum"}\n'
                                          '- Carregando: ${scannerState.isLoading}\n\n'
                                          'Estado do AST:\n'
                                          '- AST nodes: ${astState.ast.length}\n'
                                          '- Erro: ${astState.error ?? "Nenhum"}\n\n'
                                          'Estado do Código:\n'
                                          '- Código gerado: ${codeState.code != null ? "Sim" : "Não"}\n'
                                          '- Erro: ${codeState.error ?? "Nenhum"}',
                                        ),
                                        actions: [
                                          TextButton(
                                            onPressed: () => Navigator.pop(context),
                                            child: const Text('Fechar'),
                                          ),
                                        ],
                                      ),
                                    );
                                  },
                                  icon: const Icon(Icons.bug_report),
                                  label: const Text('Debug'),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    )
                  : SingleChildScrollView(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          if (scannerState.blocks.isNotEmpty) ...[
                            Padding(
                              padding: const EdgeInsets.all(16),
                              child: Text(
                                'Blocos Reconhecidos (${scannerState.blocks.length})',
                                style: const TextStyle(
                                  fontSize: 20,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                            BlockListView(blocks: scannerState.blocks),
                          ] else ...[
                            const Padding(
                              padding: EdgeInsets.all(16),
                              child: Text(
                                'Nenhum bloco reconhecido',
                                style: TextStyle(
                                  fontSize: 16,
                                  color: Colors.orange,
                                ),
                              ),
                            ),
                          ],
                          if (codeState.code != null) ...[
                            const Padding(
                              padding: EdgeInsets.all(16),
                              child: Text(
                                'Código Python Gerado',
                                style: TextStyle(
                                  fontSize: 20,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                            CodeView(code: codeState.code!),
                          ] else if (scannerState.blocks.isNotEmpty) ...[
                            const Padding(
                              padding: EdgeInsets.all(16),
                              child: Text(
                                'Processando código...',
                                style: TextStyle(
                                  fontSize: 16,
                                  color: Colors.grey,
                                ),
                              ),
                            ),
                          ],
                        ],
                      ),
                    ),
    );
  }
}

