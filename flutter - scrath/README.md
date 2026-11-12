# BrilleCode - EduBrailleCode

Aplicativo Flutter para reconhecimento de blocos físicos de programação desplugada com suporte a Braille e geração automática de código Python.

## Sobre o Projeto

Este aplicativo faz parte do projeto **Desplug Programme Blind - EduBrailleCode**, desenvolvido pelo **Laboratório Espaço Cria e Clube de Robótica Suassuna** na **ETE Ariano Vilar Suassuna - Garanhuns/PE**.

O projeto visa promover o aprendizado de programação de computadores por pessoas cegas ou com baixa visão, utilizando blocos físicos de madeira com marcações em Braille e símbolos visuais, que são reconhecidos pelo aplicativo e convertidos em código Python.

**Site do projeto**: [edubraillecode.roboticasuassuna.com.br](https://edubraillecode.roboticasuassuna.com.br/)

## Funcionalidades

- 📸 Captura de imagens de blocos físicos com Braille
- 🔍 Reconhecimento automático usando OCR (Google ML Kit)
- 🧩 Interpretação da lógica dos blocos (AST - Abstract Syntax Tree)
- 🐍 Geração automática de código Python
- 📋 Cópia e exportação de código
- ♿ Interface acessível com suporte a leitores de tela

## Arquitetura

O projeto segue **Clean Architecture** com separação em camadas:

- **Domain**: Entidades e casos de uso (lógica de negócio)
- **Data**: Serviços de visão computacional e processamento
- **Presentation**: Interface do usuário com Riverpod

## Tecnologias Utilizadas

- **Flutter** - Framework multiplataforma
- **Google ML Kit** - Reconhecimento de texto (OCR)
- **Riverpod** - Gerenciamento de estado
- **Clean Architecture** - Arquitetura limpa e testável

### Tecnologias Futuras (conforme projeto)

- Tesseract OCR
- EasyOCR
- PaddleOCR
- OpenCV para processamento de imagem

## Como executar

```bash
# Instalar dependências
flutter pub get

# Executar o aplicativo
flutter run
```

## Testes

```bash
# Executar todos os testes
flutter test

# Executar testes específicos
flutter test test/features/scanner/domain/usecases/
```

## Objetivos do Projeto

### Objetivo Geral
Promover o aprendizado de programação de computadores por pessoas cegas ou com baixa visão, por meio do uso de blocos físicos acessíveis e o auxílio de um aplicativo que interpreta esses blocos e transforma suas informações em código digital.

### Objetivos Específicos
- Criar blocos de programação com marcações em Braille e símbolos visuais
- Desenvolver um aplicativo de celular que leia os blocos e os transforme em código Python
- Utilizar materiais de fácil acesso, como MDF e resíduos sustentáveis
- Ensinar estudantes do ensino médio técnico a criar soluções acessíveis
- Tornar a proposta um modelo adaptável para outras escolas e linguagens de programação

## Desenvolvido por

**Laboratório Espaço Cria e Clube de Robótica Suassuna**  
**ETE Ariano Vilar Suassuna - Garanhuns/PE**

Parte do **Edital FACEPE ao Espaço Cria de 2024**

