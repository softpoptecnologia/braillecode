# Como Criar um Emulador Android

## Pré-requisitos

1. **Android Studio instalado**
   - Baixe em: https://developer.android.com/studio
   - Instale seguindo as instruções do site

2. **SDK Manager configurado**
   - O Android Studio já vem com o SDK Manager

## Passo a Passo Detalhado

### Método 1: Pelo Android Studio (Recomendado)

#### Passo 1: Abrir o Device Manager

1. Abra o **Android Studio**
2. No menu superior, clique em:
   - **Tools** → **Device Manager**
   - OU clique no ícone de dispositivo na barra lateral direita
   - OU use o atalho: `Ctrl + Shift + A` (Windows/Linux) ou `Cmd + Shift + A` (Mac) e digite "Device Manager"

#### Passo 2: Criar Novo Dispositivo Virtual

1. Na janela do **Device Manager**, clique no botão:
   - **Create Device** (ou "Create Virtual Device")
   - Localizado no canto superior esquerdo

#### Passo 3: Escolher o Hardware do Dispositivo

1. Uma janela "Select Hardware" aparecerá
2. Escolha uma categoria de dispositivo:
   - **Phone** (recomendado para este app)
   - **Tablet** (se preferir tela maior)
   - **TV**, **Wear**, etc.

3. Selecione um modelo específico:
   - **Recomendado**: 
     - Pixel 5
     - Pixel 6
     - Pixel 7
   - Qualquer outro também funciona

4. Clique em **Next**

#### Passo 4: Escolher a Imagem do Sistema ⚠️ IMPORTANTE

Esta é a parte mais importante para o ML Kit funcionar!

1. Na janela "System Image", você verá uma lista de imagens disponíveis

2. **⚠️ CRÍTICO**: Escolha uma imagem que tenha:
   - ✅ **"Google APIs"** no nome
   - ✅ **"Google Play"** no nome
   - ❌ **NÃO escolha** imagens com "AOSP" (sem Google APIs)

3. **Exemplos de imagens corretas**:
   ```
   ✅ Android 13.0 (Google APIs) - x86_64
   ✅ Android 12.0 (Google APIs) - x86_64
   ✅ Android 11.0 (Google APIs) - x86_64
   ✅ Android 13.0 (Google Play) - x86_64
   ```

4. **Se não tiver a imagem**:
   - Clique no botão **Download** ao lado da imagem desejada
   - Aguarde o download (pode demorar alguns minutos)
   - Depois selecione a imagem baixada

5. **Recomendação de API Level**:
   - Mínimo: **API 21** (Android 5.0)
   - Recomendado: **API 30+** (Android 11+) para melhor compatibilidade

6. Clique em **Next**

#### Passo 5: Configurar o Emulador (AVD Configuration)

1. Na janela "AVD Configuration":
   - **AVD Name**: Dê um nome descritivo
     - Exemplo: `Pixel_5_API_33`
     - Exemplo: `BrailleCode_Test`
   
   - **Startup orientation**: 
     - Portrait (retrato) - recomendado
     - Landscape (paisagem)

2. **Verifique as configurações**:
   - ✅ Graphics: "Automatic" ou "Hardware - GLES 2.0"
   - ✅ Camera: Front e Back configurados (se disponível)

3. **Opcional - Advanced Settings**:
   - Clique em "Show Advanced Settings" se quiser ajustar:
     - RAM: 2048 MB ou mais (recomendado)
     - VM heap: 512 MB
     - Internal Storage: 2048 MB ou mais

4. Clique em **Finish**

#### Passo 6: Iniciar o Emulador

1. Na lista de dispositivos do Device Manager, você verá seu novo emulador
2. Clique no botão **▶️ Play** (triângulo verde) ao lado do nome
3. Aguarde o emulador inicializar:
   - Primeira vez pode demorar 1-2 minutos
   - Você verá a tela de inicialização do Android
   - Aguarde até aparecer a tela inicial completa

### Método 2: Pela Linha de Comando (Avançado)

Se preferir usar a linha de comando:

```bash
# Listar imagens disponíveis
sdkmanager --list | grep "system-images"

# Instalar uma imagem (exemplo)
sdkmanager "system-images;android-33;google_apis;x86_64"

# Criar AVD
avdmanager create avd -n Pixel_5_API_33 -k "system-images;android-33;google_apis;x86_64" -d "pixel_5"

# Listar AVDs criados
avdmanager list avd

# Iniciar emulador
emulator -avd Pixel_5_API_33
```

## Verificar se o Emulador Está Funcionando

### 1. Verificar no Flutter

```bash
# Listar dispositivos disponíveis
flutter devices
```

Você deve ver algo como:
```
sdk gphone64 arm64 (mobile) • emulator-5554 • android-arm64  • Android 13 (API 33) (emulator)
```

### 2. Verificar Google Play Services

No emulador:
1. Abra o **Google Play Store**
2. Se aparecer, significa que Google Play Services está instalado ✅
3. Se não aparecer, você precisa usar uma imagem com Google Play

### 3. Testar o App

```bash
# Executar o app no emulador
flutter run
```

## Solução de Problemas Comuns

### ❌ Problema: "No system images installed"

**Solução**:
1. No Android Studio: **Tools** → **SDK Manager**
2. Aba **SDK Platforms**: Marque a versão Android desejada
3. Aba **SDK Tools**: Marque "Android Emulator"
4. Clique **Apply** e aguarde o download

### ❌ Problema: Emulador muito lento

**Soluções**:
- Ative **Hardware Acceleration** (HAXM no Windows, HAXM no Mac)
- Reduza a RAM do emulador (2048 MB é suficiente)
- Feche outros programas pesados

### ❌ Problema: "Google Play Services not available"

**Solução**:
- Certifique-se de usar uma imagem com **Google APIs** ou **Google Play**
- Não use imagens AOSP

### ❌ Problema: Emulador não aparece no `flutter devices`

**Soluções**:
1. Verifique se o emulador está totalmente inicializado (aguarde a tela inicial)
2. Reinicie o emulador
3. Execute `flutter doctor` para verificar problemas

## Configurações Recomendadas para Este Projeto

Para o BrailleCode funcionar bem:

- **Dispositivo**: Pixel 5 ou similar
- **API Level**: 30 ou superior (Android 11+)
- **Imagem**: Google APIs (obrigatório para ML Kit)
- **RAM**: 2048 MB mínimo
- **Armazenamento**: 2048 MB mínimo

## Próximos Passos

Depois de criar o emulador:

1. ✅ Inicie o emulador
2. ✅ Execute `flutter devices` para verificar
3. ✅ Execute `flutter run` para testar o app
4. ✅ Teste o reconhecimento de blocos

## Dicas Úteis

- **Múltiplos emuladores**: Você pode criar vários emuladores com diferentes configurações
- **Snapshots**: Use snapshots para salvar o estado do emulador e iniciar mais rápido
- **Cold Boot**: Se o emulador travar, use "Cold Boot Now" no menu do emulador
- **Performance**: Emuladores ARM são mais lentos que x86_64, mas necessários para alguns apps

## Referências

- Documentação oficial: https://developer.android.com/studio/run/emulator
- Guia Flutter: https://docs.flutter.dev/get-started/install/windows#android-setup
