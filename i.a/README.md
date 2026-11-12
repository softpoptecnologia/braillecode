# Demo de IA — BrailleCode (`i.a`)

Pasta para a **apresentação**: mostra o mesmo raciocínio do app Flutter, sem precisar abrir o celular.

## O que isso demonstra

| Etapa no app | Nesta demo |
|---|---|
| ML Kit local (enquadramento) | Explicado no roteiro (no notebook não há câmera) |
| Gemini (foto → Python) | Modo `--foto` **ou** cenários offline |
| Narração acessível | Igual ao `CodeLogicNarrator` do Flutter |

## Rodar amanhã (recomendado: offline)

```bash
cd i.a
pip install -r requirements.txt
python demo.py --roteiro
```

Ou menu interativo:

```bash
python demo.py
```

Escolha **0** para o roteiro completo com 3 cenários.

## Modo com foto real (API, igual ao app)

1. Em `config.py`, cole a chave **ou** no terminal:

```bash
set GEMINI_API_KEY=sua_chave
python demo.py --foto caminho\foto_dos_blocos.jpg
```

Se a API estiver ocupada (503), use o modo offline — a apresentação não para.

## Cenários offline

1. Atribuição (`B = 5`, `A = B`)
2. Soma e saída (`C = A + B`, `print(C)`)
3. Decisão `if` / `else`

## Arquivos

- `demo.py` — apresentação / menu
- `pipeline.py` — Gemini + fallback + cenários
- `narrador.py` — explica a lógica em português
- `config.py` — chave e modelos (espelho do app)
