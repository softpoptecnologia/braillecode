#!/usr/bin/env python3
"""
Demo de apresentação — BrailleCode / IA

Com foto real
  python demo.py --foto caminho/da/foto.jpg
"""

from __future__ import annotations

import argparse
import sys
import time

from narrador import narrar
from pipeline import CENARIOS_DEMO, pipeline_foto, pipeline_offline


def _pausa(segundos: float = 0.6) -> None:
    time.sleep(segundos)


def _caixa(titulo: str) -> None:
    linha = "=" * 56
    print()
    print(linha)
    print(f"  {titulo}")
    print(linha)


def _mostrar_resultado(resultado: dict[str, str]) -> None:
    _caixa(f"BrailleCode IA — {resultado['titulo']}")
    print(f"Modo: {resultado['modo']}")
    print(f"Cenário: {resultado['descricao']}")
    _pausa()

    print("\n[1] O que a IA leu nos blocos -> codigo Python:\n")
    print("-" * 40)
    print(resultado["codigo"].rstrip())
    print("-" * 40)
    _pausa(0.8)

    print("\n[2] Narracao acessivel (o que o aluno ouve):\n")
    print(resultado["narracao"])
    print()


def _roteiro_apresentacao() -> None:
    _caixa("Apresentação BrailleCode — Pipeline de IA")
    print(
        """
Ideia em uma frase:
  Foto dos blocos → Gemini interpreta → Python → voz explica a lógica.

No celular (app Flutter):
  1. ML Kit local → só orienta o enquadramento (áudio/vibração)
  2. Gemini (API)  → entende os blocos e gera Python
  3. Narrador      → explica variáveis e decisões em português

Nesta pasta (demo de notebook):
  • Modo OFFLINE → cenários fixos (seguro para apresentar)
  • Modo FOTO    → mesma API do app (precisa de internet + chave)
"""
    )
    input("Pressione Enter para ver os 3 cenários offline...")

    for cid in ("1", "2", "3"):
        print("\nSimulando leitura dos blocos", end="", flush=True)
        for _ in range(3):
            print(".", end="", flush=True)
            _pausa(0.35)
        print(" ok")
        _mostrar_resultado(pipeline_offline(cid))
        if cid != "3":
            input("Enter para o próximo cenário...")

    _caixa("Fim da demo offline")
    print(
        "No app real, a etapa da API roda no celular após a captura guiada.\n"
        "Para testar com foto:  python demo.py --foto sua_foto.jpg\n"
    )


def _menu() -> None:
    while True:
        _caixa("Menu — Demo IA BrailleCode")
        print("  0) Roteiro completo de apresentação (recomendado)")
        for cid, item in CENARIOS_DEMO.items():
            print(f"  {cid}) {item['titulo']} — {item['descricao']}")
        print("  n) Narrar um código Python digitado")
        print("  f) Interpretar uma foto (API Gemini)")
        print("  q) Sair")
        escolha = input("\nEscolha: ").strip().lower()

        if escolha == "q":
            print("Até logo!")
            return
        if escolha == "0":
            _roteiro_apresentacao()
        elif escolha in CENARIOS_DEMO:
            _mostrar_resultado(pipeline_offline(escolha))
        elif escolha == "n":
            print("Cole o código Python. Linha vazia + Enter encerra:\n")
            linhas: list[str] = []
            while True:
                linha = input()
                if linha == "":
                    break
                linhas.append(linha)
            codigo = "\n".join(linhas)
            print("\nNarração:\n")
            print(narrar(codigo))
            print()
        elif escolha == "f":
            caminho = input("Caminho da foto (.jpg/.png): ").strip().strip('"')
            try:
                print("Enviando à API Gemini (como no app)...")
                _mostrar_resultado(pipeline_foto(caminho))
            except Exception as e:  # noqa: BLE001
                print(f"\nNão deu para usar a API agora: {e}")
                print("Use o modo offline (opção 0) para a apresentação.\n")
        else:
            print("Opção inválida.")


def main() -> int:
    # Evita erro de encoding no terminal Windows (cp1252).
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Demo IA BrailleCode")
    parser.add_argument(
        "--foto",
        help="Caminho de uma foto dos blocos (usa API Gemini)",
    )
    parser.add_argument(
        "--roteiro",
        action="store_true",
        help="Roda direto o roteiro de apresentação offline",
    )
    parser.add_argument(
        "--cenario",
        choices=sorted(CENARIOS_DEMO.keys()),
        help="Roda um cenário offline específico",
    )
    args = parser.parse_args()

    if args.foto:
        try:
            _mostrar_resultado(pipeline_foto(args.foto))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"Erro: {e}", file=sys.stderr)
            return 1

    if args.roteiro:
        _roteiro_apresentacao()
        return 0

    if args.cenario:
        _mostrar_resultado(pipeline_offline(args.cenario))
        return 0

    _menu()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
