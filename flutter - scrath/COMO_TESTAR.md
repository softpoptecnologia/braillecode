# 🧪 Como Testar o App

## Problema: Tela de Resultado Vazia

Se a tela de resultado está vazia, pode ser porque:

1. **OCR não reconheceu nenhum texto** - Verifique os logs no terminal
2. **Nenhum bloco foi classificado** - O texto pode não corresponder aos padrões esperados
3. **Erro silencioso** - Verifique os logs para erros

## Como Ver os Logs

Quando você executar `flutter run`, os logs aparecerão no terminal. Procure por:

```
=== OCR RECONHECEU ===
Total de blocos de texto: X
  Linha: "texto reconhecido"
======================
```

E depois:

```
=== BLOCOS CLASSIFICADOS ===
Total: X
  tipo: parâmetros
============================
```

## Testando com Texto Simples

Para testar, fotografe uma imagem com texto simples como:

```
start
A = N
B = N
C = A + B
if
C > N
Saida A
else
Saida B
```

## O Que Verificar

1. ✅ **Logs mostram texto reconhecido?**
   - Se SIM: O OCR está funcionando
   - Se NÃO: Problema com iluminação ou qualidade da imagem

2. ✅ **Blocos são classificados?**
   - Se SIM: O classificador está funcionando
   - Se NÃO: O texto não corresponde aos padrões esperados

3. ✅ **Código é gerado?**
   - Se SIM: Tudo funcionando!
   - Se NÃO: Verifique se há blocos suficientes

## Solução Rápida

Se a tela ficar vazia:

1. Pressione `r` no terminal para hot reload
2. Ou pressione `R` para hot restart
3. Ou feche e abra o app novamente
4. Tente fotografar novamente com melhor iluminação

## Mensagens que Você Verá

- **"Nenhum bloco reconhecido"** = OCR não encontrou texto válido
- **"Processando código..."** = Blocos encontrados, gerando código
- **"Erro ao processar imagem"** = Erro no processamento



