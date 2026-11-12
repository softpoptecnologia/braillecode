# ⚡ Teste Rápido - 5 Minutos

## 🚀 Teste Mais Rápido (Windows)

### Opção 1: Script Automático

```powershell
# No PowerShell, execute:
.\testar.ps1
```

Ou no CMD:
```cmd
testar.bat
```

### Opção 2: Comandos Manuais

```bash
# 1. Instalar dependências
flutter pub get

# 2. Verificar erros
flutter analyze

# 3. Executar testes
flutter test

# 4. Executar app (se tiver dispositivo)
flutter run
```

---

## ✅ O Que Verificar em 5 Minutos

### 1. Dependências Instaladas? (30 segundos)
```bash
flutter pub get
```
✅ Deve instalar sem erros

### 2. Código Sem Erros? (1 minuto)
```bash
flutter analyze
```
✅ Deve mostrar "No issues found!" ou poucos warnings

### 3. Testes Passam? (2 minutos)
```bash
flutter test
```
✅ Deve mostrar "All tests passed!"

### 4. App Compila? (1 minuto)
```bash
flutter build apk --debug
```
✅ Deve compilar sem erros (mesmo que não tenha dispositivo)

### 5. Estrutura Correta? (30 segundos)
Verifique se existem estas pastas:
- ✅ `lib/features/scanner/`
- ✅ `lib/features/generator/`
- ✅ `test/features/`

---

## 🎯 Teste Mínimo Funcional

Se você só quer saber se **funciona**, execute:

```bash
flutter test test/features/scanner/data/services/block_classifier_test.dart
```

Este teste verifica se o classificador de blocos funciona - é o coração do app!

**Resultado esperado:** ✅ "All tests passed!"

---

## 📱 Teste no Dispositivo (Se Tiver)

```bash
# Ver dispositivos
flutter devices

# Executar no dispositivo
flutter run
```

**O que testar:**
1. ✅ App abre
2. ✅ Botão "Ler Blocos" aparece
3. ✅ Câmera abre ao tocar
4. ✅ Foto pode ser tirada

---

## ❌ Se Algo Der Errado

### Erro: "flutter: command not found"
→ Flutter não está instalado ou não está no PATH

### Erro: "No devices found"
→ Normal se não tiver dispositivo conectado

### Erro: "Target of URI doesn't exist"
→ Execute: `flutter pub get`

### Testes falhando
→ Veja o erro específico e consulte `GUIA_TESTES.md`

---

## 📊 Status Rápido

Execute e veja o resultado:

```bash
flutter doctor
```

Deve mostrar:
- ✅ Flutter instalado
- ✅ Dart instalado
- ✅ Android toolchain (se for Android)
- ⚠️ Device (pode estar vazio se não tiver dispositivo)

---

**Tempo total:** ~5 minutos  
**Resultado:** Você saberá se o app está funcionando! 🎉



