# Como Testar no Emulador Android

## ✅ Sim, funciona no emulador!

O Google ML Kit funciona perfeitamente no emulador Android, desde que você configure corretamente.

## Requisitos do Emulador

### 1. **Imagem do Sistema com Google APIs**
   - Ao criar o emulador no Android Studio, escolha uma imagem que inclua **"Google APIs"** ou **"Google Play"**
   - ❌ **NÃO use** imagens "AOSP" ou sem Google APIs
   - ✅ **Use** imagens como:
     - `system-images;android-33;google_apis;x86_64`
     - `system-images;android-30;google_apis_play;x86_64`

### 2. **Android API Level 21+**
   - O projeto já está configurado para API 21+
   - Recomendado: API 30 ou superior para melhor compatibilidade

### 3. **Google Play Services Atualizado**
   - O emulador precisa ter Google Play Services instalado e atualizado
   - Versão mínima: 19.8.31 ou superior
   - Se necessário, atualize através do Google Play Store no emulador

### 4. **Conexão com Internet**
   - O emulador precisa de internet para baixar os modelos ML do Google ML Kit
   - A primeira vez pode demorar um pouco enquanto baixa o modelo

## Como Criar o Emulador Correto

### No Android Studio:

1. **Abra o AVD Manager**:
   - Tools → Device Manager
   - Ou clique no ícone de dispositivo na barra de ferramentas

2. **Crie um Novo Dispositivo Virtual**:
   - Clique em "Create Device"
   - Escolha um dispositivo (ex: Pixel 5)
   - Clique em "Next"

3. **Escolha a Imagem do Sistema**:
   - ⚠️ **IMPORTANTE**: Escolha uma imagem com **"Google APIs"** ou **"Google Play"**
   - Exemplo: `Android 13.0 (Google APIs) - x86_64`
   - Clique em "Download" se necessário
   - Clique em "Next"

4. **Configure o Emulador**:
   - Nome: qualquer nome (ex: "Pixel_5_API_33")
   - Clique em "Finish"

5. **Inicie o Emulador**:
   - Clique no botão ▶️ ao lado do emulador criado
   - Aguarde o emulador inicializar completamente

## Testando o App

### 1. Verifique se o emulador está rodando:
```bash
flutter devices
```

### 2. Execute o app:
```bash
flutter run
```

### 3. Teste o Reconhecimento:
   - No emulador, clique em "Carregar Imagem"
   - Selecione uma imagem de teste com texto/blocos
   - O ML Kit deve reconhecer o texto

## Solução de Problemas

### ❌ Erro: "Model download failed"
**Solução**: 
- Verifique se o emulador tem internet
- Atualize o Google Play Services no emulador
- Reinicie o emulador

### ❌ Erro: "ML Kit not available"
**Solução**:
- Certifique-se de que está usando uma imagem com Google APIs
- Verifique se o Google Play Services está instalado

### ❌ Nenhum texto reconhecido
**Solução**:
- Verifique se a imagem tem texto legível
- Use imagens com bom contraste
- Aguarde alguns segundos na primeira execução (download do modelo)

## Diferença: Emulador vs Navegador

| Plataforma | ML Kit Funciona? | Requisitos |
|------------|------------------|------------|
| **Emulador Android** | ✅ **SIM** | Google APIs + Play Services |
| **Navegador Web** | ❌ **NÃO** | Não suportado |
| **Dispositivo Físico** | ✅ **SIM** | Android 5.0+ |

## Dica Extra

Para testar com imagens no emulador:
1. Arraste e solte uma imagem na tela do emulador
2. Ou use o botão "Carregar Imagem" no app
3. Ou tire uma foto usando a câmera virtual do emulador

## Próximos Passos

Depois de configurar o emulador, você pode:
- Testar reconhecimento de blocos
- Verificar a geração de código Python
- Testar todas as funcionalidades do app
