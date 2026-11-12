# 🔍 Como Ver os Logs de Debug

## Onde Ver os Logs

Quando você executar `flutter run`, os logs aparecerão no terminal onde você executou o comando.

## Logs Importantes para Procurar

### 1. Quando Tira a Foto
```
ScannerCameraPage: Tirando foto...
ScannerCameraPage: Foto tirada: /caminho/arquivo.jpg
ScannerCameraPage: Imagem carregada: X bytes
ScannerCameraPage: Navegando para ResultPage...
```

### 2. Quando Chega na Página de Resultado
```
ResultPage: initState chamado
ResultPage: PostFrameCallback executado, iniciando processamento...
=== INICIANDO PROCESSAMENTO ===
Tamanho da imagem: X bytes
```

### 3. Quando Processa a Imagem
```
VisionService: Iniciando detecção...
VisionService: Tamanho imagem original: X bytes
VisionService: Pré-processando imagem...
ImagePreprocessor: Decodificando imagem...
VisionService: Processando imagem com OCR...
```

### 4. Quando OCR Reconhece Texto
```
=== OCR RECONHECEU ===
Total de blocos de texto: X
  Linha: "texto reconhecido"
======================
```

### 5. Quando Classifica Blocos
```
=== BLOCOS CLASSIFICADOS ===
Total: X
  tipo: parâmetros
============================
```

## Se Não Ver Nenhum Log

Se você não ver nenhum log começando com `ScannerCameraPage:` ou `ResultPage:`, significa que:

1. **A foto não foi tirada** - Verifique se o botão de câmera funciona
2. **A navegação não aconteceu** - Pode haver erro silencioso
3. **O app travou** - Verifique se há erros no terminal

## O Que Fazer

1. **Procure por "ERRO"** nos logs - Isso mostra onde está falhando
2. **Procure por "flutter"** nos logs - Erros do Flutter aparecem assim
3. **Procure por "Exception"** - Exceções não tratadas

## Exemplo de Logs Normais

```
ScannerCameraPage: Tirando foto...
ScannerCameraPage: Foto tirada: /data/.../image.jpg
ScannerCameraPage: Imagem carregada: 245678 bytes
ScannerCameraPage: Navegando para ResultPage...
ResultPage: initState chamado
ResultPage: PostFrameCallback executado, iniciando processamento...
=== INICIANDO PROCESSAMENTO ===
Tamanho da imagem: 245678 bytes
Chamando detectBlocks...
VisionService: Iniciando detecção...
VisionService: Tamanho imagem original: 245678 bytes
VisionService: Pré-processando imagem...
ImagePreprocessor: Decodificando imagem...
ImagePreprocessor: Imagem decodificada: 4032x3024
VisionService: Processando imagem com OCR...
=== OCR RECONHECEU ===
Total de blocos de texto: 3
  Linha: "start"
  Linha: "A = N"
  Linha: "if"
======================
=== BLOCOS CLASSIFICADOS ===
Total: 3
  start: 
  assignment: A, N
  conditional: 
============================
```

## Se os Logs Pararem em Algum Lugar

- **Para em "Processando imagem com OCR..."** = OCR está travando (pode demorar alguns segundos)
- **Para em "Decodificando imagem..."** = Formato de imagem não suportado
- **Não aparece nenhum log** = Código não está sendo executado (hot reload pode ajudar)

## Hot Reload

Pressione `r` no terminal para recarregar sem perder estado, ou `R` para restart completo.



