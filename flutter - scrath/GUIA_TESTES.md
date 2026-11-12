# 🧪 Guia de Testes - BrilleCode

Este guia mostra como testar o aplicativo passo a passo.

## 📋 Índice

1. [Testes Unitários](#testes-unitários)
2. [Testes de Integração](#testes-de-integração)
3. [Testes Manuais no App](#testes-manuais-no-app)
4. [Verificação de Funcionalidades](#verificação-de-funcionalidades)
5. [Solução de Problemas](#solução-de-problemas)

---

## 1. Testes Unitários

### Executar todos os testes

```bash
flutter test
```

### Executar testes específicos

```bash
# Testar classificador de blocos
flutter test test/features/scanner/data/services/block_classifier_test.dart

# Testar casos de uso
flutter test test/features/scanner/domain/usecases/

# Testar geração de código
flutter test test/features/generator/data/repositories/code_repository_impl_test.dart
```

### O que cada teste verifica:

✅ **block_classifier_test.dart**
- Reconhece blocos START
- Classifica atribuições simples (A = N)
- Classifica atribuições com operações (C = A + B)
- Reconhece blocos IF/ELSE
- Reconhece condições (C > N)
- Reconhece saídas (Saida A)

✅ **detect_blocks_usecase_test.dart**
- Verifica se o caso de uso retorna blocos corretamente
- Trata erros adequadamente

✅ **parse_blocks_to_ast_usecase_test.dart**
- Converte blocos em AST
- Valida estrutura da árvore

✅ **generate_python_code_usecase_test.dart**
- Gera código Python válido
- Formata código corretamente

✅ **code_repository_impl_test.dart**
- Gera código para atribuições
- Gera código para operações binárias
- Gera código para condicionais (if/else)

---

## 2. Testes de Integração

### Verificar estrutura do projeto

```bash
# Verificar se não há erros de análise
flutter analyze

# Verificar formatação
dart format --set-exit-if-changed lib/ test/
```

### Verificar dependências

```bash
# Verificar se todas as dependências estão instaladas
flutter pub get

# Verificar dependências desatualizadas
flutter pub outdated
```

---

## 3. Testes Manuais no App

### Pré-requisitos

1. ✅ Flutter instalado e configurado
2. ✅ Dispositivo Android ou emulador conectado
3. ✅ Permissões de câmera concedidas

### Passo a passo

#### 1. Instalar e executar o app

```bash
# Instalar dependências
flutter pub get

# Executar no dispositivo/emulador
flutter run
```

#### 2. Testar Tela Inicial

✅ **Verificar:**
- [ ] App abre sem erros
- [ ] Tela inicial mostra botão "Ler Blocos"
- [ ] Ícone de blocos está visível
- [ ] Texto descritivo aparece

#### 3. Testar Captura de Imagem

✅ **Verificar:**
- [ ] Câmera abre ao tocar "Ler Blocos"
- [ ] Preview da câmera aparece
- [ ] Botão de captura está visível
- [ ] Foto é capturada ao tocar no botão

#### 4. Testar Reconhecimento de Blocos

**Preparar uma imagem de teste:**

Crie uma imagem com texto simples como:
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

✅ **Verificar:**
- [ ] App processa a imagem
- [ ] Indicador de carregamento aparece
- [ ] Lista de blocos reconhecidos aparece
- [ ] Cada bloco mostra tipo correto
- [ ] Blocos estão ordenados de cima para baixo

#### 5. Testar Geração de Código

✅ **Verificar:**
- [ ] Código Python é gerado
- [ ] Código está formatado corretamente
- [ ] Indentação está correta
- [ ] Sintaxe Python é válida

**Exemplo de código esperado:**
```python
A = N
B = N
C = A + B
if C > N:
    print(A)
else:
    print(B)
```

#### 6. Testar Funcionalidades de Código

✅ **Copiar código:**
- [ ] Botão de copiar funciona
- [ ] Código é copiado para área de transferência
- [ ] Mensagem de confirmação aparece

✅ **Exportar código:**
- [ ] Botão de exportar está disponível
- [ ] (Funcionalidade em desenvolvimento)

---

## 4. Verificação de Funcionalidades

### Checklist Completo

#### 🎯 Funcionalidades Principais

- [ ] **Captura de imagem** funciona
- [ ] **Reconhecimento OCR** identifica texto
- [ ] **Classificação de blocos** funciona corretamente
- [ ] **Parsing para AST** converte blocos corretamente
- [ ] **Geração de código Python** funciona
- [ ] **Cópia de código** funciona
- [ ] **Interface responsiva** e intuitiva

#### 🔍 Reconhecimento de Blocos

- [ ] Reconhece bloco START
- [ ] Reconhece atribuições simples (A = N)
- [ ] Reconhece atribuições com operações (C = A + B)
- [ ] Reconhece blocos IF
- [ ] Reconhece condições (C > N)
- [ ] Reconhece blocos ELSE
- [ ] Reconhece saídas (Saida A, Saida B)

#### 🐍 Geração de Código

- [ ] Gera código Python válido
- [ ] Indentação correta para if/else
- [ ] Operadores matemáticos corretos (+, -, *, /)
- [ ] Operadores de comparação corretos (>, <, ==)
- [ ] Comandos print() corretos

#### ♿ Acessibilidade (Básica)

- [ ] Textos têm tamanho adequado
- [ ] Contraste de cores adequado
- [ ] Botões são grandes o suficiente
- [ ] Navegação é intuitiva

---

## 5. Solução de Problemas

### ❌ Erro: "Target of URI doesn't exist"

**Causa:** Dependências não instaladas

**Solução:**
```bash
flutter clean
flutter pub get
```

### ❌ Erro: "Camera permission denied"

**Causa:** Permissões não concedidas

**Solução:**
1. Vá em Configurações do dispositivo
2. Apps > BrilleCode > Permissões
3. Ative permissão de Câmera

### ❌ Erro: "No devices found"

**Causa:** Nenhum dispositivo conectado

**Solução:**
```bash
# Verificar dispositivos conectados
flutter devices

# Se usar emulador, inicie um:
# Android Studio > AVD Manager > Start
```

### ❌ Testes falhando

**Causa:** Imports ou dependências incorretas

**Solução:**
```bash
# Verificar erros
flutter analyze

# Reinstalar dependências
flutter pub get

# Executar testes com verbose
flutter test --verbose
```

### ❌ OCR não reconhece texto

**Possíveis causas:**
1. Imagem muito escura/clara
2. Texto muito pequeno
3. Contraste insuficiente

**Soluções:**
- Melhorar iluminação
- Aumentar tamanho do texto na imagem
- Usar fundo branco com texto preto

---

## 📊 Testes de Performance

### Verificar tempo de processamento

```bash
# Executar com profiling
flutter run --profile

# Verificar uso de memória
flutter run --verbose
```

### Métricas esperadas:

- ⏱️ **Captura de imagem:** < 1 segundo
- ⏱️ **Reconhecimento OCR:** 2-5 segundos
- ⏱️ **Geração de código:** < 1 segundo
- 💾 **Uso de memória:** < 100MB

---

## 🎯 Testes Específicos por Funcionalidade

### Teste 1: Bloco Simples

**Entrada:** Imagem com "start"

**Saída esperada:**
- 1 bloco reconhecido
- Tipo: START
- Código Python: (vazio ou comentário)

### Teste 2: Atribuição Simples

**Entrada:** Imagem com "A = N"

**Saída esperada:**
- 1 bloco reconhecido
- Tipo: ASSIGNMENT
- Código Python: `A = N`

### Teste 3: Operação Binária

**Entrada:** Imagem com "C = A + B"

**Saída esperada:**
- 1 bloco reconhecido
- Tipo: ASSIGNMENT
- Código Python: `C = A + B`

### Teste 4: Condicional Completo

**Entrada:** Imagem com:
```
if
C > N
Saida A
else
Saida B
```

**Saída esperada:**
- 4 blocos reconhecidos
- Código Python:
```python
if C > N:
    print(A)
else:
    print(B)
```

---

## ✅ Checklist Final

Antes de considerar o app pronto:

- [ ] Todos os testes unitários passam
- [ ] App executa sem erros
- [ ] Câmera funciona
- [ ] OCR reconhece texto básico
- [ ] Blocos são classificados corretamente
- [ ] Código Python é gerado corretamente
- [ ] Interface é responsiva
- [ ] Não há erros de análise (`flutter analyze`)

---

## 📝 Notas de Teste

**Data do teste:** _______________

**Testador:** _______________

**Dispositivo:** _______________

**Versão do Flutter:** _______________

**Resultados:**
- Testes unitários: ✅ / ❌
- Testes manuais: ✅ / ❌
- Performance: ✅ / ❌

**Problemas encontrados:**
1. 
2. 
3. 

**Sugestões:**
1. 
2. 
3. 



