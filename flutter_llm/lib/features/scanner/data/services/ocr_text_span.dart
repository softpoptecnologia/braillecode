/// Texto reconhecido pelo OCR com posição na imagem.
class OcrTextSpan {
  const OcrTextSpan({
    required this.text,
    required this.x,
    required this.y,
    required this.width,
    required this.height,
  });

  final String text;
  final double x;
  final double y;
  final double width;
  final double height;
}
