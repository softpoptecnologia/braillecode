# Algoritmo do BrilleCode (reconhecimento de texto)

O aplicativo **não “adivinha”** o programa: ele executa um **algoritmo em etapas** que transforma a **foto das peças** em **código Python**.

Hoje o reconhecimento usa só o **texto escrito** nas peças (OCR). O Braille nas peças continua útil para o aluno (tátil); a câmera lê as letras e símbolos.

---

## Ideia em uma frase

> Fotografar os blocos → ler o texto de cada um → entender o tipo de comando → montar a estrutura do programa → gerar Python.

---

## Etapas do algoritmo

```
[1] Captura     → foto ou imagem da galeria
[2] OCR         → extrai linhas de texto (ex.: "if", "A = N", "Saida A")
[3] Classificação → cada linha vira um tipo de bloco
[4] AST         → monta a árvore lógica (ordem, if/else)
[5] Geração     → escreve o código Python equivalente
```

### 1) Captura
O usuário tira foto ou carrega imagem dos blocos montados.

### 2) OCR (reconhecimento óptico de caracteres)
O Google ML Kit lê a imagem e devolve o **texto** com posição na tela.  
Palavras da mesma linha são agrupadas (ex.: `A`, `=`, `N` → `A = N`).

### 3) Classificação
Cada linha de texto é comparada com padrões conhecidos.
O app **mostra o que identificou** em cada peça (ex.: `A = 5`, `A = B`).

| Texto nas peças | O algoritmo identifica | Exemplo na tela |
|-----------------|------------------------|-----------------|
| `A = 5` | atribuição com número | `A = 5` |
| `A = B` (e B for 5 no programa) | atribuição entre variáveis | `A = B` → no Python depois `B = 5` e `A = B` |
| `B = 5` | valor de B | `B = 5` |
| `C = A + B` | operação | `C = A + B` |
| `if` + `B > A` | condicional | `se (if)` e `B > A` |
| `Saida C` | saída | `print(C)` |

**Exemplo de peças montadas:**

1. Peça `B = 5` → identifica **B = 5**  
2. Peça `A = B` → identifica **A = B** (A recebe o valor de B, que é 5)  
3. Código gerado:

```python
B = 5
A = B
```

### 4) AST (árvore sintática)
Os blocos ordenados de cima para baixo viram uma estrutura lógica, por exemplo:

- atribuições
- `if` + condição + comandos do “sim”
- `else` + comandos do “não”

### 5) Geração de código + narração
A AST é convertida em Python. Em seguida o app **narra em voz alta** (português) o que identificou e o código gerado — para acessibilidade.

Exemplo falado: *“Identifiquei 2 blocos. 1: B igual a 5. 2: A igual a B. Código Python gerado: …”*

Botão 🔊 na tela de resultado repete a narração.

A AST é convertida em Python, por exemplo:

```python
A = N
B = N
C = A + B
if C > N:
  print(A)
else:
  print(B)
```

---

## Por que isso é um algoritmo?

1. Tem **entrada** (imagem) e **saída** (código).  
2. Segue **passos fixos e ordenados**.  
3. Usa **regras** (padrões de texto → tipo de bloco).  
4. É **repetível**: a mesma imagem bem legível tende ao mesmo resultado.

Não é “inteligência mágica”: é um **pipeline de visão + regras + geração de código**.

---

## O que melhora o resultado

- Peças com **bom contraste** (ex.: peça escura + texto claro e grosso)
- Boa iluminação e foto de cima
- Texto legível (letras e símbolos bem desenhados)

---

## Onde está no código (Flutter)

| Etapa | Arquivo principal |
|-------|-------------------|
| OCR | `lib/features/scanner/data/services/mlkit_ocr_service.dart` |
| Orquestra visão | `lib/features/scanner/data/services/vision_service.dart` |
| Classificação | `lib/features/scanner/data/services/block_classifier.dart` |
| AST | `lib/features/scanner/data/repositories/ast_repository_impl.dart` |
| Python | `lib/features/generator/data/repositories/code_repository_impl.dart` |
