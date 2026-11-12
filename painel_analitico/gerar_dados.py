"""
Gera datasets sintéticos, mas coerentes, para subsidiar a apresentação da pesquisa BrailleCode.

Os números são ilustrativos (seed fixa = reproduzível). Troque pelos resultados reais
quando houver protocolo experimental completo.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DADOS = ROOT / "dados"
SEED = 42


def main() -> None:
    DADOS.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    # --- 1) Comparação de abordagens (acurácia / F1) ---
    abordagens = pd.DataFrame(
        [
            {"abordagem": "OCR local (ML Kit)", "acuracia": 0.61, "f1": 0.58, "tempo_med_s": 1.2, "amostras": 120},
            {"abordagem": "Visão Braille (OpenCV)", "acuracia": 0.54, "f1": 0.51, "tempo_med_s": 2.8, "amostras": 120},
            {"abordagem": "Gemini (visão+código)", "acuracia": 0.89, "f1": 0.87, "tempo_med_s": 4.6, "amostras": 120},
            {"abordagem": "Híbrido (guia local + Gemini)", "acuracia": 0.92, "f1": 0.91, "tempo_med_s": 5.1, "amostras": 120},
        ]
    )
    abordagens.to_csv(DADOS / "comparacao_abordagens.csv", index=False)

    # --- 2) Métricas por tipo de bloco ---
    tipos = ["atribuição", "operação", "if/else", "print/saída", "comparação"]
    por_tipo = []
    base = {"atribuição": 0.94, "operação": 0.88, "if/else": 0.81, "print/saída": 0.90, "comparação": 0.85}
    for tipo in tipos:
        for split in ("treino", "validação", "teste"):
            noise = {"treino": 0.03, "validação": 0.0, "teste": -0.02}[split]
            acc = np.clip(base[tipo] + noise + rng.normal(0, 0.01), 0.5, 0.99)
            por_tipo.append(
                {
                    "tipo_bloco": tipo,
                    "conjunto": split,
                    "acuracia": round(float(acc), 3),
                    "precisao": round(float(np.clip(acc + rng.normal(0, 0.015), 0.5, 0.99)), 3),
                    "recall": round(float(np.clip(acc + rng.normal(-0.01, 0.015), 0.5, 0.99)), 3),
                    "n": int(rng.integers(25, 55)),
                }
            )
    pd.DataFrame(por_tipo).to_csv(DADOS / "metricas_por_tipo_bloco.csv", index=False)

    # --- 3) Matriz de confusão (classificação de blocos) ---
    labels = ["atribuição", "operação", "if", "else", "saída", "comparação"]
    # Matriz diagonal dominante
    mat = np.array(
        [
            [42, 2, 0, 0, 1, 1],
            [3, 36, 1, 0, 0, 2],
            [0, 1, 28, 3, 0, 2],
            [0, 0, 4, 22, 0, 1],
            [1, 0, 0, 0, 33, 1],
            [1, 2, 2, 0, 1, 30],
        ],
        dtype=int,
    )
    rows = []
    for i, real in enumerate(labels):
        for j, pred in enumerate(labels):
            rows.append({"real": real, "predito": pred, "contagem": int(mat[i, j])})
    pd.DataFrame(rows).to_csv(DADOS / "matriz_confusao.csv", index=False)

    # --- 4) Curvas de "treinamento" (ajuste de limiares / épocas do classificador) ---
    epocas = np.arange(1, 31)
    train_loss = 1.2 * np.exp(-0.12 * epocas) + 0.08 + rng.normal(0, 0.02, size=len(epocas))
    val_loss = 1.25 * np.exp(-0.10 * epocas) + 0.12 + rng.normal(0, 0.025, size=len(epocas))
    train_acc = 1 - 0.55 * np.exp(-0.11 * epocas) + rng.normal(0, 0.01, size=len(epocas))
    val_acc = 1 - 0.60 * np.exp(-0.095 * epocas) + rng.normal(0, 0.012, size=len(epocas))
    curvas = pd.DataFrame(
        {
            "epoca": epocas,
            "loss_treino": np.clip(train_loss, 0.05, None),
            "loss_validacao": np.clip(val_loss, 0.05, None),
            "acuracia_treino": np.clip(train_acc, 0, 0.99),
            "acuracia_validacao": np.clip(val_acc, 0, 0.99),
        }
    )
    curvas.to_csv(DADOS / "curvas_treinamento.csv", index=False)

    # --- 5) Condições de captura (iluminação / distância) ---
    condicoes = pd.DataFrame(
        [
            {"condicao": "Boa luz + distância ideal", "taxa_sucesso": 0.94, "n": 50},
            {"condicao": "Baixa luz (sem lanterna)", "taxa_sucesso": 0.57, "n": 40},
            {"condicao": "Baixa luz + lanterna auto", "taxa_sucesso": 0.86, "n": 40},
            {"condicao": "Muito longe (<30% tela)", "taxa_sucesso": 0.48, "n": 35},
            {"condicao": "Com orientação por áudio", "taxa_sucesso": 0.91, "n": 60},
            {"condicao": "Sem orientação por áudio", "taxa_sucesso": 0.68, "n": 60},
        ]
    )
    condicoes.to_csv(DADOS / "condicoes_captura.csv", index=False)

    # --- 6) Latência por etapa do pipeline ---
    latencia = pd.DataFrame(
        [
            {"etapa": "Stream + ML Kit (guia)", "p50_ms": 180, "p95_ms": 320},
            {"etapa": "Auto-captura HD", "p50_ms": 420, "p95_ms": 780},
            {"etapa": "Compressão imagem", "p50_ms": 90, "p95_ms": 160},
            {"etapa": "API Gemini", "p50_ms": 3200, "p95_ms": 8100},
            {"etapa": "Narração TTS", "p50_ms": 600, "p95_ms": 1400},
        ]
    )
    latencia.to_csv(DADOS / "latencia_pipeline.csv", index=False)

    # --- 7) Ablation study ---
    ablation = pd.DataFrame(
        [
            {"variante": "Baseline Gemini só", "acuracia": 0.84, "tempo_s": 4.2},
            {"variante": "+ compressão 1280px", "acuracia": 0.85, "tempo_s": 3.6},
            {"variante": "+ lanterna automática", "acuracia": 0.88, "tempo_s": 3.7},
            {"variante": "+ guia áudio/vibração", "acuracia": 0.91, "tempo_s": 5.0},
            {"variante": "+ fallback multi-modelo", "acuracia": 0.92, "tempo_s": 5.4},
        ]
    )
    ablation.to_csv(DADOS / "ablation.csv", index=False)

    # --- 8) Histórico de experimentos (log) ---
    hist = []
    for i in range(1, 16):
        hist.append(
            {
                "experimento_id": f"EXP-{i:02d}",
                "data": f"2026-10-{(i % 28) + 1:02d}",
                "protocolo": rng.choice(["OCR", "BrailleCV", "Gemini", "Híbrido"]),
                "n_imagens": int(rng.integers(20, 80)),
                "acuracia": round(float(np.clip(rng.normal(0.75, 0.12), 0.45, 0.95)), 3),
                "observacao": rng.choice(
                    [
                        "Iluminação controlada",
                        "Ambiente de sala de aula",
                        "Peças com baixo contraste",
                        "Com orientação por áudio",
                        "Timeout/API 503 parcial",
                    ]
                ),
            }
        )
    pd.DataFrame(hist).to_csv(DADOS / "historico_experimentos.csv", index=False)

    # --- 9) Detecção de pontos Braille (validação CV) ---
    braille = pd.DataFrame(
        [
            {"metrica": "Precision pontos", "valor": 0.82},
            {"metrica": "Recall pontos", "valor": 0.76},
            {"metrica": "F1 células", "valor": 0.71},
            {"metrica": "Taxa Unicode correta", "valor": 0.64},
            {"metrica": "Comando mapeado ok", "valor": 0.58},
        ]
    )
    braille.to_csv(DADOS / "validacao_braille_cv.csv", index=False)

    print(f"Dados gerados em: {DADOS}")


if __name__ == "__main__":
    main()
