/// Configuração local da API Gemini.
/// Cole sua chave abaixo (Google AI Studio) — NÃO commite a chave real.
class ApiConfig {
  /// Deixe vazio no Git. Localmente: cole a chave ou use
  /// `--dart-define=GEMINI_API_KEY=sua_chave`.
  static const String geminiApiKey = '';

  /// Modelo principal — preferir Flash leve (mais rápido / menos fila).
  static const String geminiModel = 'gemini-2.0-flash';

  /// Reservas: em 503 troca na hora (sem esperar muito no mesmo modelo).
  static const List<String> geminiFallbackModels = [
    'gemini-3.5-flash-lite',
    'gemini-flash-latest',
    'gemini-2.5-flash',
  ];
}
