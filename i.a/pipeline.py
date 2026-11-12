"""
Pipeline de IA do BrailleCode (versão demonstração).

Espelha o fluxo do app Flutter:
  foto dos blocos → Gemini → Python → narração da lógica
"""

from __future__ import annotations

import time
from pathlib import Path

from config import (
    GEMINI_API_KEY,
    GEMINI_FALLBACK_MODELS,
    GEMINI_MODEL,
    GEMINI_PROMPT,
)
from narrador import narrar

# Cenários prontos para apresentar SEM depender da API (modo offline).
CENARIOS_DEMO: dict[str, dict[str, str]] = {
    "1": {
        "titulo": "Atribuição simples",
        "descricao": "Blocos: B = 5  e  A = B",
        "codigo": "B = 5\nA = B\n",
    },
    "2": {
        "titulo": "Soma e saída",
        "descricao": "Blocos: A = 2, B = 3, C = A + B, Saída C",
        "codigo": "A = 2\nB = 3\nC = A + B\nprint(C)\n",
    },
    "3": {
        "titulo": "Decisão if / else",
        "descricao": "Blocos: A = 5, B = 3, if A > B → print(A) senão print(B)",
        "codigo": "A = 5\nB = 3\nif A > B:\n    print(A)\nelse:\n    print(B)\n",
    },
}


def _modelos() -> list[str]:
    vistos: set[str] = set()
    lista: list[str] = []
    for nome in [GEMINI_MODEL, *GEMINI_FALLBACK_MODELS]:
        n = nome.strip()
        if n and n not in vistos:
            vistos.add(n)
            lista.append(n)
    return lista[:3]


def _eh_sobrecarga(erro: BaseException) -> bool:
    t = str(erro).upper()
    return any(
        x in t
        for x in ("503", "UNAVAILABLE", "HIGH DEMAND", "RESOURCE_EXHAUSTED", "429", "TIMEOUT")
    )


def _limpar_markdown(texto: str) -> str:
    texto = texto.strip()
    if texto.startswith("```"):
        linhas = texto.splitlines()
        if linhas:
            linhas = linhas[1:]
        if linhas and linhas[-1].strip() == "```":
            linhas = linhas[:-1]
        texto = "\n".join(linhas).strip()
    return texto


def interpretar_imagem_com_gemini(caminho_imagem: str | Path) -> str:
    """Mesma ideia de processImageWithGemini do Flutter."""
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "Chave Gemini não configurada. "
            "Defina GEMINI_API_KEY ou edite config.py — "
            "ou use o modo offline da demo."
        )

    try:
        import google.generativeai as genai
    except ImportError as e:
        raise RuntimeError(
            "Instale as dependências: pip install -r requirements.txt"
        ) from e

    caminho = Path(caminho_imagem)
    if not caminho.is_file():
        raise FileNotFoundError(f"Imagem não encontrada: {caminho}")

    genai.configure(api_key=GEMINI_API_KEY)
    dados = caminho.read_bytes()
    ultimo_erro: BaseException | None = None

    for i, nome in enumerate(_modelos()):
        try:
            model = genai.GenerativeModel(nome)
            resposta = model.generate_content(
                [
                    GEMINI_PROMPT,
                    {"mime_type": "image/jpeg", "data": dados},
                ]
            )
            texto = (resposta.text or "").strip()
            if not texto:
                raise RuntimeError("Modelo não retornou código.")
            return _limpar_markdown(texto)
        except Exception as e:  # noqa: BLE001 — demo precisa trocar de modelo
            ultimo_erro = e
            if i < len(_modelos()) - 1:
                time.sleep(0.4)
                continue
            break

    if ultimo_erro and _eh_sobrecarga(ultimo_erro):
        raise RuntimeError(
            "Serviço ocupado no momento. Use o modo offline da apresentação."
        ) from ultimo_erro
    raise RuntimeError(
        f"Falha ao interpretar a imagem: {ultimo_erro}"
    ) from ultimo_erro


def pipeline_offline(cenario_id: str) -> dict[str, str]:
    """Simula o que o app faz, com cenários tipicos dos blocos."""
    if cenario_id not in CENARIOS_DEMO:
        raise KeyError(f"Cenário inválido: {cenario_id}")
    item = CENARIOS_DEMO[cenario_id]
    codigo = item["codigo"]
    return {
        "titulo": item["titulo"],
        "descricao": item["descricao"],
        "codigo": codigo,
        "narracao": narrar(codigo),
        "modo": "offline (simulação para apresentação)",
    }


def pipeline_foto(caminho_imagem: str | Path) -> dict[str, str]:
    """Fluxo real: imagem → Gemini → narração."""
    codigo = interpretar_imagem_com_gemini(caminho_imagem)
    return {
        "titulo": "Foto dos blocos",
        "descricao": str(caminho_imagem),
        "codigo": codigo,
        "narracao": narrar(codigo),
        "modo": "API Gemini (igual ao app)",
    }
