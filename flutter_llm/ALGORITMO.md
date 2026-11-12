# Algoritmo do BrilleCode (captura guiada + Gemini)

O aplicativo transforma a **foto das peças** em **código Python** com dois papéis distintos:

1. **No aparelho (rápido):** ML Kit + áudio/vibração só para **enquadrar** os blocos.
2. **Na nuvem (preciso):** Gemini 2.0 Flash **interpreta** a foto e devolve Python.

O Braille nas peças continua útil para o aluno (tátil). A câmera e o Gemini leem o texto impresso e a estrutura visual (incluindo indentação).

---

## Ideia em uma frase

> Orientar o enquadramento por áudio → auto-capturar → Gemini gera o Python → narrar o resultado.

---

## Etapas do algoritmo

```
[1] Stream da câmera  → luminosidade + bounding box dos textos (ML Kit)
[2] Orientação        → TTS/vibração (aproxime, afaste, esquerda…)
[3] Estabilidade 1.5s → auto-captura em alta resolução
[4] Gemini 2.0 Flash  → imagem → código Python
[5] Feedback          → TTS do código + tela de resultado
```

### 1–3) Captura acessível (`CaptureScreen`)
- Ambiente escuro → lanterna + aviso sonoro.
- Blocos cortados / longe / perto → instruções faladas (debounce ~500 ms).
- Enquadramento estável por 1,5 s → vibração dupla + “Perfeito! Capturando foto…”.

### 4) Gemini
Prompt fixo pede **apenas** Python executável, respeitando variáveis, `print`, `if`/`else` e indentação visual.

### 5) Resultado
A tela mostra a foto + o código; a voz narra o Python gerado.

---

## Como configurar a chave da API

Cole a chave em `lib/core/api_config.dart`:

```dart
static const String geminiApiKey = 'sua_chave_aqui';
```

Opcional: ainda dá para sobrescrever na linha de comando com
`--dart-define=GEMINI_API_KEY=...`.

---

## O que melhora o resultado

- Peças com **bom contraste**
- Boa iluminação (ou lanterna automática)
- Enquadramento completo (orientação por áudio ajuda nisso)

---

## Onde está no código (Flutter)

| Etapa | Arquivo principal |
|-------|-------------------|
| OCR | `lib/features/scanner/data/services/mlkit_ocr_service.dart` |
| Orquestra visão | `lib/features/scanner/data/services/vision_service.dart` |
| Classificação | `lib/features/scanner/data/services/block_classifier.dart` |
| AST | `lib/features/scanner/data/repositories/ast_repository_impl.dart` |
| Python | `lib/features/generator/data/repositories/code_repository_impl.dart` |
