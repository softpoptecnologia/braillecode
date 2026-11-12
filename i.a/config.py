"""Configuração do demo (mesma ideia do flutter_llm/lib/core/api_config.dart)."""

import os

# Cole a chave aqui OU use: set GEMINI_API_KEY=sua_chave
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# Mesmos modelos do app Flutter (principal + reservas)
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-flash-latest",
    "gemini-2.5-flash",
]

# Prompt alinhado ao app
GEMINI_PROMPT = (
    "Analise a imagem com blocos físicos de programação (texto/Braille). "
    "Identifique variáveis, print, if/else e respeite a indentação visual. "
    "Retorne APENAS o código Python executável, sem markdown."
)
