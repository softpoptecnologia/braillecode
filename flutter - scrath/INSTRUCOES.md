# Instruções de Instalação e Execução

## Pré-requisitos

1. Flutter SDK (versão 3.0.0 ou superior)
2. Dart SDK (incluído no Flutter)
3. Android Studio ou VS Code com extensões Flutter
4. Dispositivo Android ou emulador para testes

## Instalação

1. Clone o repositório ou navegue até o diretório do projeto:
```bash
cd brillecode
```

2. Instale as dependências:
```bash
flutter pub get
```

3. Para gerar código gerado (se necessário):
```bash
flutter pub run build_runner build
```

## Configuração Android

O arquivo `android/app/src/main/AndroidManifest.xml` já está configurado com as permissões necessárias:
- Permissão de câmera
- Permissão de internet
- Features de câmera

## Executando o Aplicativo

### Em um dispositivo físico:
1. Conecte seu dispositivo Android via USB
2. Habilite o modo desenvolvedor e depuração USB
3. Execute:
```bash
flutter run
```

### Em um emulador:
1. Inicie um emulador Android
2. Execute:
```bash
flutter run
```

## Executando Testes

Para executar todos os testes:
```bash
flutter test
```

Para executar testes específicos:
```bash
flutter test test/features/scanner/domain/usecases/detect_blocks_usecase_test.dart
```

## Estrutura do Projeto

```
lib/
├── core/                    # Código compartilhado
│   ├── app.dart            # Configuração do app
│   └── errors/             # Tratamento de erros
├── features/
│   ├── scanner/            # Módulo de scanner
│   │   ├── data/           # Implementações de dados
│   │   ├── domain/         # Lógica de negócio
│   │   └── presentation/   # Interface do usuário
│   └── generator/          # Módulo de geração de código
│       ├── data/
│       ├── domain/
│       └── presentation/
└── main.dart               # Ponto de entrada

test/                       # Testes automatizados
android/                    # Configuração Android
```

## Funcionalidades Principais

1. **Captura de Imagem**: Usa a câmera do dispositivo para fotografar blocos físicos
2. **Reconhecimento**: Usa Google ML Kit para OCR e reconhecimento de texto
3. **Classificação**: Identifica tipos de blocos (start, assignment, if, else, output)
4. **Parsing**: Converte blocos em AST (Abstract Syntax Tree)
5. **Geração de Código**: Gera código Python equivalente

## Fluxo de Uso

1. Abra o aplicativo
2. Toque em "Ler Blocos"
3. Fotografe os blocos físicos organizados
4. Aguarde o processamento
5. Visualize os blocos reconhecidos
6. Veja o código Python gerado
7. Copie ou exporte o código

## Solução de Problemas

### Erro de permissão de câmera
- Verifique se as permissões estão configuradas no AndroidManifest.xml
- Conceda permissões manualmente nas configurações do dispositivo

### Erro ao processar imagem
- Certifique-se de que a imagem está bem iluminada
- Os blocos devem estar claramente visíveis
- Tente melhorar o contraste da imagem

### Dependências não encontradas
- Execute `flutter pub get` novamente
- Verifique se está usando Flutter 3.0.0 ou superior
- Limpe o cache: `flutter clean && flutter pub get`

## Próximos Passos

Consulte `SUGESTOES_MELHORIAS.md` para ideias de melhorias futuras.



