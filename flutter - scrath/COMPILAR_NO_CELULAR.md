# 📱 Como Compilar e Instalar no Celular

Guia passo a passo para compilar e instalar o BrilleCode no seu dispositivo Android.

## 🔧 Pré-requisitos

1. ✅ Celular Android conectado via USB
2. ✅ Depuração USB ativada no celular
3. ✅ Flutter instalado e configurado
4. ✅ Drivers USB do celular instalados

---

## 📋 Passo a Passo

### 1. Conectar o Celular

1. Conecte o celular ao computador via cabo USB
2. No celular, aparecerá uma notificação "Conectar via USB"
3. Toque nela e selecione **"Transferência de arquivos"** ou **"MTP"**

### 2. Ativar Depuração USB

1. Vá em **Configurações** > **Sobre o telefone**
2. Toque 7 vezes em **"Número da compilação"** (ativa o Modo Desenvolvedor)
3. Volte para **Configurações** > **Opções do desenvolvedor**
4. Ative **"Depuração USB"**
5. Aceite o aviso de segurança

### 3. Verificar se o Celular Está Conectado

Abra o terminal/PowerShell e execute:

```bash
flutter devices
```

Você deve ver seu celular listado, por exemplo:
```
SM A528B (mobile) • RQCT40287EY • android-arm64 • Android 14 (API 34)
```

### 4. Compilar e Instalar Diretamente

#### Opção A: Compilar e Instalar (Recomendado)

```bash
flutter run
```

O Flutter vai:
- ✅ Compilar o app
- ✅ Instalar no celular automaticamente
- ✅ Abrir o app no celular
- ✅ Mostrar logs em tempo real

#### Opção B: Compilar APK e Instalar Manualmente

**Passo 1: Gerar APK Debug**
```bash
flutter build apk --debug
```

O APK será gerado em:
```
build\app\outputs\flutter-apk\app-debug.apk
```

**Passo 2: Instalar no Celular**

**Método 1: Via ADB (Automático)**
```bash
flutter install
```

**Método 2: Via ADB Manual**
```bash
adb install build\app\outputs\flutter-apk\app-debug.apk
```

**Método 3: Manual (Copiar APK)**
1. Copie o arquivo `app-debug.apk` para o celular
2. No celular, abra o arquivo
3. Permita "Fontes desconhecidas" se solicitado
4. Toque em "Instalar"

#### Opção C: Compilar APK Release (Para Distribuição)

```bash
flutter build apk --release
```

O APK será gerado em:
```
build\app\outputs\flutter-apk\app-release.apk
```

---

## 🚀 Comandos Rápidos

### Compilar e Executar Diretamente
```bash
flutter run
```

### Compilar e Executar em Dispositivo Específico
```bash
flutter run -d RQCT40287EY
```
(Substitua `RQCT40287EY` pelo ID do seu dispositivo - veja com `flutter devices`)

### Compilar APK Debug
```bash
flutter build apk --debug
```

### Compilar APK Release
```bash
flutter build apk --release
```

### Instalar APK Compilado
```bash
flutter install
```

### Ver Logs do App em Tempo Real
```bash
flutter logs
```

---

## 🔍 Solução de Problemas

### ❌ Erro: "No devices found"

**Solução:**
1. Verifique se o cabo USB está conectado
2. Verifique se a depuração USB está ativada
3. Tente desconectar e reconectar o cabo
4. Execute: `adb devices` para verificar conexão

### ❌ Erro: "USB debugging is disabled"

**Solução:**
1. Vá em Configurações > Opções do desenvolvedor
2. Ative "Depuração USB"
3. Aceite o aviso de segurança

### ❌ Erro: "Permission denied" ao instalar

**Solução:**
1. No celular, vá em Configurações > Segurança
2. Ative "Fontes desconhecidas" ou "Instalar apps desconhecidos"
3. Tente instalar novamente

### ❌ Erro: "Gradle build failed"

**Solução:**
```bash
cd android
./gradlew clean
cd ..
flutter clean
flutter pub get
flutter run
```

### ❌ App não abre após instalar

**Solução:**
1. Verifique os logs: `flutter logs`
2. Tente reinstalar: `flutter install`
3. Verifique se há erros: `flutter analyze`

---

## 📱 Verificar se Está Funcionando

Após instalar, você deve ver:

1. ✅ Ícone do app "BrilleCode" na tela inicial
2. ✅ App abre sem erros
3. ✅ Tela inicial mostra "Reconhecimento de Blocos"
4. ✅ Botão "Ler Blocos" funciona
5. ✅ Câmera abre ao tocar no botão

---

## 🎯 Dicas Importantes

### Hot Reload (Atualização Rápida)

Quando o app está rodando com `flutter run`, você pode:

- Pressione **`r`** no terminal para **hot reload** (recarrega mudanças rápidas)
- Pressione **`R`** para **hot restart** (reinicia o app)
- Pressione **`q`** para **sair**

### Modo Release vs Debug

- **Debug**: Mais lento, mas mostra erros detalhados
- **Release**: Mais rápido, otimizado para produção

Para compilar release:
```bash
flutter build apk --release
```

### Tamanho do APK

- **Debug APK**: ~50-100 MB (maior, inclui debug info)
- **Release APK**: ~20-40 MB (menor, otimizado)

---

## 📝 Checklist Rápido

Antes de compilar, verifique:

- [ ] Celular conectado via USB
- [ ] Depuração USB ativada
- [ ] `flutter devices` mostra seu celular
- [ ] Dependências instaladas (`flutter pub get`)
- [ ] Sem erros críticos (`flutter analyze`)

---

## 🎉 Pronto!

Agora você pode compilar e instalar o app no seu celular!

**Comando mais simples:**
```bash
flutter run
```

Isso compila, instala e abre o app automaticamente no seu celular! 🚀



