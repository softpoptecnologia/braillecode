# Como Rodar no Navegador

## Configuração

O projeto já está configurado para rodar no navegador. A estrutura web foi criada automaticamente.

## Como Executar

```bash
# Instalar dependências
flutter pub get

# Rodar no navegador (Chrome por padrão)
flutter run -d chrome

# Ou especificar outro navegador
flutter run -d edge
flutter run -d web-server
```

## Funcionalidades Disponíveis no Web

✅ **Carregar Imagem**: A opção "Carregar Imagem" funciona perfeitamente no navegador, permitindo selecionar arquivos de imagem do computador.

❌ **Tirar Foto**: A opção de tirar foto com a câmera **não está disponível** no navegador (apenas em dispositivos móveis).

## Limitação Importante: Google ML Kit

⚠️ **O Google ML Kit não funciona no navegador**. O pacote `google_mlkit_text_recognition` é específico para iOS e Android.

### Alternativas para Web (Futuro)

Para implementar OCR no web, será necessário usar uma das seguintes alternativas:

1. **Tesseract.js** - Port JavaScript do Tesseract OCR
2. **Google Cloud Vision API** - API HTTP da Google
3. **Azure Computer Vision API** - API HTTP da Microsoft
4. **AWS Rekognition** - Serviço da Amazon

### Status Atual

Atualmente, o app pode ser executado no navegador e a interface funciona, mas o reconhecimento de texto **não funcionará** até que uma alternativa web seja implementada.

## Próximos Passos

Para habilitar OCR completo no web, será necessário:

1. Criar uma interface abstrata para OCR
2. Implementar uma versão web usando uma das alternativas acima
3. Usar condicionais (`kIsWeb`) para escolher o serviço correto

## Testando a Interface

Mesmo sem OCR funcionando, você pode testar a interface:

1. Execute `flutter run -d chrome`
2. Clique em "Carregar Imagem"
3. Selecione uma imagem
4. A interface será exibida (mas o processamento não funcionará)
