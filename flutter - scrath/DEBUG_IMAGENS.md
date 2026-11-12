# Debug de Imagens Processadas

## Onde encontrar as imagens processadas

O aplicativo agora salva automaticamente **TODAS as imagens** em cada etapa do processamento para debug. Você pode encontrá-las em:

### Android
- **Caminho**: Diretório de documentos do aplicativo (geralmente `/data/data/com.example.brillecode/app_flutter/debug_images/` ou similar)
- **Para encontrar o caminho exato**, verifique os logs do aplicativo quando processar uma imagem
- **Ou via ADB**: 
  ```bash
  # Primeiro, encontre o caminho do diretório de documentos
  adb shell run-as com.example.brillecode ls -la /data/data/com.example.brillecode/app_flutter/
  
  # Ou use o diretório externo (mais fácil de acessar)
  adb shell ls -la /storage/emulated/0/Android/data/com.example.brillecode/files/debug_images/
  
  # Baixa todas as imagens de debug para o computador
  adb pull /storage/emulated/0/Android/data/com.example.brillecode/files/debug_images/ ./debug_images/
  ```

### Como acessar via ADB (Android Debug Bridge)

1. **Conecte o celular via USB** e habilite "Depuração USB"
2. **Processe uma imagem** no aplicativo (tire uma foto dos blocos)
3. **Verifique os logs** - o aplicativo mostrará o caminho exato onde as imagens foram salvas
4. **Abra o terminal** e execute:
   ```bash
   # Lista as imagens de debug (ajuste o caminho conforme mostrado nos logs)
   adb shell ls -la /caminho/para/debug_images/
   
   # Baixa todas as imagens de debug para o computador
   adb pull /caminho/para/debug_images/ ./debug_images/
   ```

## Tipos de imagens salvas

As imagens são salvas com prefixos numéricos para indicar a ordem de processamento:

1. **`01_original_*.png`**: Imagem original capturada pela câmera
2. **`02_high_res_*.png`**: Imagem após redimensionamento para alta resolução
3. **`03_adjusted_*.png`**: Imagem após ajuste de brilho/contraste
4. **`04_ocr_input_*_*.png`**: Imagem exata que foi enviada ao OCR (uma para cada estratégia: original, high_res, adjusted)
5. **`05_ocr_result_*_*.png`**: Imagem com anotações mostrando o que o OCR reconheceu (retângulos verdes ao redor do texto detectado)

## Arquivos de texto de debug

Além das imagens, também são salvos arquivos de texto com os resultados do OCR:

- **`ocr_result_*_*.txt`**: Contém informações detalhadas sobre o que foi reconhecido pelo OCR em cada estratégia
  - Estratégia usada
  - Timestamp
  - Total de blocos detectados
  - Lista completa de todos os textos reconhecidos

## Melhorias implementadas

### 1. Cálculo de Threshold Corrigido
- Agora usa valores absolutos (0-255) em vez de normalizados
- Threshold adaptativo baseado na luminância média
- Inversão correta para texto escuro em fundo claro

### 2. Pré-processamento Agressivo
- Nova função `applyAggressivePreprocessing()` que aplica:
  - Contraste muito alto (2.5x)
  - Redução de brilho (-0.2)
  - Gamma ajustado (1.5)
  - Sharpening mais agressivo
  - Thresholding adaptativo

### 3. Estratégia em 3 Etapas
1. **Primeira tentativa**: Ajuste de brilho/contraste + sharpening
2. **Segunda tentativa**: Se falhar, aplica thresholding binário
3. **Terceira tentativa**: Se ainda falhar, aplica pré-processamento agressivo

### 4. Salvamento Automático para Debug
- **TODAS as imagens** em cada etapa são salvas automaticamente
- Imagens anotadas mostram exatamente o que o OCR reconheceu (com retângulos verdes)
- Arquivos de texto com todos os textos reconhecidos
- Permite visualizar exatamente o que está sendo enviado ao OCR
- Facilita identificar problemas no pré-processamento e no reconhecimento

## Como usar para debug

1. **Fotografe os blocos** normalmente
2. **Verifique os logs** no terminal - o aplicativo mostrará:
   - O caminho onde as imagens foram salvas
   - Quantos blocos de texto foram detectados em cada estratégia
   - Todos os textos reconhecidos
3. **Acesse as imagens de debug** via ADB:
   ```bash
   # O caminho exato será mostrado nos logs, mas geralmente é:
   adb pull /data/data/com.example.brillecode/app_flutter/debug_images/ ./debug_images/
   ```
4. **Analise as imagens**:
   - Compare `01_original` com `02_high_res` e `03_adjusted` para ver o pré-processamento
   - Veja `04_ocr_input_*` para ver exatamente o que foi enviado ao OCR
   - Veja `05_ocr_result_*` para ver o que o OCR reconheceu (retângulos verdes)
   - Leia os arquivos `.txt` para ver todos os textos reconhecidos
5. **Identifique o problema**:
   - Se o OCR não reconhece nada: veja se a imagem está clara o suficiente
   - Se reconhece errado: veja se o pré-processamento está distorcendo o texto
   - Se reconhece parcialmente: veja quais letras estão sendo perdidas
6. **Ajuste os parâmetros** se necessário baseado nas imagens salvas

## Próximos passos

Se o OCR ainda não funcionar após essas melhorias, considere:

1. **Usar OCR alternativo**: Tesseract, EasyOCR ou PaddleOCR
2. **Detecção por contornos**: Identificar blocos pela forma física
3. **Reconhecimento de Braille**: Implementar reconhecimento específico de padrões Braille
4. **Machine Learning**: Treinar modelo específico para os blocos do projeto

