import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:path_provider/path_provider.dart';
import 'package:path/path.dart' as path;

class DebugImagesPage extends StatefulWidget {
  const DebugImagesPage({super.key});

  @override
  State<DebugImagesPage> createState() => _DebugImagesPageState();
}

class _DebugImagesPageState extends State<DebugImagesPage> {
  List<FileSystemEntity> _images = [];
  bool _isLoading = true;
  String? _error;
  Directory? _debugDir;

  @override
  void initState() {
    super.initState();
    _loadImages();
  }

  Future<void> _loadImages() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      // Tenta encontrar o diretório de debug
      Directory? debugDir;
      
      if (Platform.isAndroid) {
        // Tenta Downloads primeiro
        final externalDir = await getExternalStorageDirectory();
        if (externalDir != null) {
          final storagePath = externalDir.path.split('/Android')[0];
          debugDir = Directory(path.join(storagePath, 'Download', 'BrailleCodeDebug'));
        }
      }
      
      // Fallback: diretório de documentos
      if (debugDir == null || !await debugDir.exists()) {
        if (kIsWeb) {
          // Web não suporta getApplicationDocumentsDirectory
          debugDir = null;
        } else {
          try {
            final appDir = await getApplicationDocumentsDirectory();
            debugDir = Directory(path.join(appDir.path, 'debug_images'));
          } catch (e) {
            debugDir = null;
          }
        }
      }
      
      // Fallback: diretório temporário (apenas se não for web)
      if (debugDir != null && !await debugDir.exists()) {
        if (kIsWeb) {
          // Web não suporta diretórios temporários
          debugDir = null;
        } else {
          try {
            final tempDir = await getTemporaryDirectory();
            debugDir = Directory(path.join(tempDir.path, 'debug_images'));
          } catch (e) {
            debugDir = null;
          }
        }
      }

      if (debugDir != null && await debugDir.exists()) {
        _debugDir = debugDir;
        final files = debugDir.listSync()
            .where((file) => file.path.toLowerCase().endsWith('.png'))
            .toList()
          ..sort((a, b) => b.path.compareTo(a.path)); // Mais recentes primeiro
        
        setState(() {
          _images = files;
          _isLoading = false;
        });
      } else {
        setState(() {
          _error = 'Diretório de debug não encontrado. Processe uma imagem primeiro.';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _error = 'Erro ao carregar imagens: $e';
        _isLoading = false;
      });
    }
  }

  Future<void> _shareImage(File imageFile) async {
    // Para compartilhar, vamos usar o compartilhamento nativo
    // Por enquanto, mostra um diálogo com o caminho
    if (!mounted) return;
    
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Compartilhar Imagem'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Caminho: ${imageFile.path}'),
            const SizedBox(height: 16),
            const Text('Para compartilhar, copie o arquivo do diretório:'),
            const SizedBox(height: 8),
            Text(
              _debugDir?.path ?? 'N/A',
              style: const TextStyle(fontSize: 12, fontFamily: 'monospace'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('OK'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Imagens de Debug'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadImages,
            tooltip: 'Atualizar',
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24.0),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        const Icon(Icons.error_outline, size: 64, color: Colors.red),
                        const SizedBox(height: 16),
                        Text(
                          _error!,
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontSize: 16),
                        ),
                        const SizedBox(height: 24),
                        ElevatedButton.icon(
                          onPressed: _loadImages,
                          icon: const Icon(Icons.refresh),
                          label: const Text('Tentar Novamente'),
                        ),
                      ],
                    ),
                  ),
                )
              : _images.isEmpty
                  ? Center(
                      child: Padding(
                        padding: const EdgeInsets.all(24.0),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Icon(Icons.image_not_supported, size: 64, color: Colors.grey),
                            const SizedBox(height: 16),
                            const Text(
                              'Nenhuma imagem de debug encontrada.',
                              textAlign: TextAlign.center,
                              style: TextStyle(fontSize: 16),
                            ),
                            const SizedBox(height: 8),
                            Text(
                              'Processe uma imagem primeiro para gerar arquivos de debug.',
                              textAlign: TextAlign.center,
                              style: TextStyle(fontSize: 14, color: Colors.grey[600]),
                            ),
                            if (_debugDir != null) ...[
                              const SizedBox(height: 24),
                              Text(
                                'Diretório: ${_debugDir!.path}',
                                textAlign: TextAlign.center,
                                style: const TextStyle(fontSize: 12, fontFamily: 'monospace'),
                              ),
                            ],
                          ],
                        ),
                      ),
                    )
                  : Column(
                      children: [
                        if (_debugDir != null)
                          Container(
                            width: double.infinity,
                            padding: const EdgeInsets.all(12),
                            color: Colors.blue[50],
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const Text(
                                  'Localização:',
                                  style: TextStyle(fontWeight: FontWeight.bold),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  _debugDir!.path,
                                  style: const TextStyle(fontSize: 12, fontFamily: 'monospace'),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  'Total: ${_images.length} imagem(ns)',
                                  style: TextStyle(fontSize: 12, color: Colors.grey[700]),
                                ),
                              ],
                            ),
                          ),
                        Expanded(
                          child: GridView.builder(
                            padding: const EdgeInsets.all(8),
                            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                              crossAxisCount: 2,
                              crossAxisSpacing: 8,
                              mainAxisSpacing: 8,
                              childAspectRatio: 0.75,
                            ),
                            itemCount: _images.length,
                            itemBuilder: (context, index) {
                              final imageFile = _images[index] as File;
                              final fileName = path.basename(imageFile.path);
                              
                              return Card(
                                clipBehavior: Clip.antiAlias,
                                child: InkWell(
                                  onTap: () => _showImageDialog(imageFile),
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.stretch,
                                    children: [
                                      Expanded(
                                        child: Image.file(
                                          imageFile,
                                          fit: BoxFit.cover,
                                          errorBuilder: (context, error, stackTrace) {
                                            return const Center(
                                              child: Icon(Icons.error, color: Colors.red),
                                            );
                                          },
                                        ),
                                      ),
                                      Padding(
                                        padding: const EdgeInsets.all(8.0),
                                        child: Column(
                                          crossAxisAlignment: CrossAxisAlignment.start,
                                          children: [
                                            Text(
                                              fileName,
                                              style: const TextStyle(
                                                fontSize: 12,
                                                fontWeight: FontWeight.bold,
                                              ),
                                              maxLines: 1,
                                              overflow: TextOverflow.ellipsis,
                                            ),
                                            const SizedBox(height: 4),
                                            Text(
                                              _getFileSize(imageFile),
                                              style: TextStyle(
                                                fontSize: 10,
                                                color: Colors.grey[600],
                                              ),
                                            ),
                                          ],
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              );
                            },
                          ),
                        ),
                      ],
                    ),
    );
  }

  void _showImageDialog(File imageFile) {
    showDialog(
      context: context,
      builder: (context) => Dialog(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            AppBar(
              title: Text(path.basename(imageFile.path)),
              actions: [
                IconButton(
                  icon: const Icon(Icons.share),
                  onPressed: () {
                    Navigator.pop(context);
                    _shareImage(imageFile);
                  },
                  tooltip: 'Compartilhar',
                ),
              ],
            ),
            Flexible(
              child: InteractiveViewer(
                child: Image.file(imageFile),
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Caminho: ${imageFile.path}'),
                  const SizedBox(height: 8),
                  Text('Tamanho: ${_getFileSize(imageFile)}'),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  String _getFileSize(File file) {
    try {
      final size = file.lengthSync();
      if (size < 1024) {
        return '$size B';
      } else if (size < 1024 * 1024) {
        return '${(size / 1024).toStringAsFixed(1)} KB';
      } else {
        return '${(size / (1024 * 1024)).toStringAsFixed(1)} MB';
      }
    } catch (e) {
      return 'N/A';
    }
  }
}


