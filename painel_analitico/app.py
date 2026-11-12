"""
Painel analítico — BrailleCode
Subsídio visual para apresentação de pesquisa: validação, treinamento, ablação e latência.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DADOS = Path(__file__).resolve().parent / "dados"

st.set_page_config(
    page_title="BrailleCode — Painel Analítico",
    page_icon="📊",
    layout="wide",
)

PALETTE = ["#10B981", "#34D399", "#6EE7B7", "#059669", "#047857", "#A7F3D0"]


@st.cache_data
def carregar(nome: str) -> pd.DataFrame:
    path = DADOS / nome
    if not path.exists():
        raise FileNotFoundError(
            f"Arquivo ausente: {path.name}. Execute: python gerar_dados.py"
        )
    return pd.read_csv(path)


def kpi(label: str, value: str, help_text: str = "") -> None:
    st.metric(label, value, help=help_text or None)


def main() -> None:
    st.title("Painel Analítico — BrailleCode")
    st.caption(
        "Indicadores de testes, validação e treinamento para subsidiar a pesquisa "
        "(blocos físicos → programa Python acessível)."
    )

    with st.expander("Nota metodológica (ler na apresentação)", expanded=False):
        st.markdown(
            """
            - Os CSVs em `dados/` são **reproduzíveis** (`seed=42` em `gerar_dados.py`).
            - Servem como **modelo de análise** alinhado ao pipeline real do projeto
              (ML Kit local + Gemini + narração + protótipo Braille OpenCV).
            - Substitua pelos resultados do protocolo experimental definitivo quando houver
              banco de imagens anotado e termos de consentimento.
            - Métricas principais: **acurácia / F1** na geração correta do Python,
              **sucesso de captura** com orientação por áudio, **latência** ponta a ponta.
            """
        )

    try:
        abordagens = carregar("comparacao_abordagens.csv")
        por_tipo = carregar("metricas_por_tipo_bloco.csv")
        confusao = carregar("matriz_confusao.csv")
        curvas = carregar("curvas_treinamento.csv")
        condicoes = carregar("condicoes_captura.csv")
        latencia = carregar("latencia_pipeline.csv")
        ablation = carregar("ablation.csv")
        historico = carregar("historico_experimentos.csv")
        braille = carregar("validacao_braille_cv.csv")
    except FileNotFoundError as e:
        st.error(str(e))
        st.stop()

    # KPIs topo
    melhor = abordagens.sort_values("acuracia", ascending=False).iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi("Melhor abordagem", f"{melhor['acuracia']*100:.0f}%", melhor["abordagem"])
    with c2:
        kpi("F1 híbrido", f"{abordagens.loc[abordagens['abordagem'].str.contains('Híbrido'), 'f1'].iloc[0]*100:.0f}%")
    with c3:
        kpi("Sucesso c/ áudio", f"{condicoes.loc[condicoes['condicao'].str.contains('Com orientação'), 'taxa_sucesso'].iloc[0]*100:.0f}%")
    with c4:
        kpi("Gemini p50", f"{latencia.loc[latencia['etapa'].str.contains('Gemini'), 'p50_ms'].iloc[0]/1000:.1f}s")

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            "Comparação de abordagens",
            "Validação por bloco",
            "Treinamento",
            "Captura & acessibilidade",
            "Ablação & latência",
            "Experimentos",
        ]
    )

    # ---- Tab 1 ----
    with tab1:
        st.subheader("Desempenho das abordagens avaliadas")
        col_a, col_b = st.columns(2)
        with col_a:
            fig = px.bar(
                abordagens,
                x="abordagem",
                y=["acuracia", "f1"],
                barmode="group",
                color_discrete_sequence=PALETTE[:2],
                labels={"value": "Score", "variable": "Métrica", "abordagem": "Abordagem"},
                title="Acurácia e F1 por abordagem",
            )
            fig.update_layout(yaxis_tickformat=".0%", legend_title="")
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            fig = px.scatter(
                abordagens,
                x="tempo_med_s",
                y="acuracia",
                size="amostras",
                color="abordagem",
                color_discrete_sequence=PALETTE,
                title="Trade-off: tempo médio × acurácia",
                labels={"tempo_med_s": "Tempo médio (s)", "acuracia": "Acurácia"},
            )
            fig.update_layout(yaxis_tickformat=".0%")
            st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            "**Leitura para a banca:** o híbrido (orientação local + Gemini) obtém a "
            "melhor qualidade; o OCR/CV locais são mais rápidos, porém insuficientes "
            "sozinhos para a geração fiel do programa."
        )
        st.dataframe(abordagens, use_container_width=True, hide_index=True)

        st.subheader("Protótipo visão Braille (OpenCV)")
        fig = px.bar(
            braille,
            x="metrica",
            y="valor",
            color="valor",
            color_continuous_scale="Greens",
            title="Validação do detector de pontos/células",
        )
        fig.update_layout(yaxis_tickformat=".0%", coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    # ---- Tab 2 ----
    with tab2:
        st.subheader("Métricas por tipo de bloco e conjunto")
        conjunto = st.selectbox("Conjunto", ["teste", "validação", "treino"], index=0)
        subset = por_tipo[por_tipo["conjunto"] == conjunto]
        fig = px.bar(
            subset,
            x="tipo_bloco",
            y=["acuracia", "precisao", "recall"],
            barmode="group",
            color_discrete_sequence=PALETTE[:3],
            title=f"Desempenho no conjunto de {conjunto}",
        )
        fig.update_layout(yaxis_tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Matriz de confusão (classificação de blocos)")
        pivot = confusao.pivot(index="real", columns="predito", values="contagem").fillna(0)
        fig = px.imshow(
            pivot,
            text_auto=True,
            color_continuous_scale="Greens",
            aspect="auto",
            title="Real (linhas) × Predito (colunas)",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "Erros mais frequentes: confusão if/else e comparação vs operação — "
            "coerente com peças visualmente semelhantes."
        )

    # ---- Tab 3 ----
    with tab3:
        st.subheader("Curvas de treinamento / ajuste do classificador")
        st.markdown(
            "Simulação de 30 épocas no ajuste do classificador de padrões de bloco "
            "(ou calibração de limiares). Use para ilustrar convergência e overfitting."
        )
        col_a, col_b = st.columns(2)
        with col_a:
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=curvas["epoca"],
                    y=curvas["loss_treino"],
                    name="Loss treino",
                    line=dict(color="#10B981"),
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=curvas["epoca"],
                    y=curvas["loss_validacao"],
                    name="Loss validação",
                    line=dict(color="#047857", dash="dash"),
                )
            )
            fig.update_layout(
                title="Loss × época",
                xaxis_title="Época",
                yaxis_title="Loss",
            )
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=curvas["epoca"],
                    y=curvas["acuracia_treino"],
                    name="Acurácia treino",
                    line=dict(color="#34D399"),
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=curvas["epoca"],
                    y=curvas["acuracia_validacao"],
                    name="Acurácia validação",
                    line=dict(color="#059669", dash="dash"),
                )
            )
            fig.update_layout(
                title="Acurácia × época",
                xaxis_title="Época",
                yaxis_title="Acurácia",
                yaxis_tickformat=".0%",
            )
            st.plotly_chart(fig, use_container_width=True)

        best_epoch = int(curvas["acuracia_validacao"].idxmax()) + 1
        best_val = curvas["acuracia_validacao"].max()
        st.success(
            f"Melhor validação na época **{best_epoch}** "
            f"(acurácia {best_val*100:.1f}%)."
        )

    # ---- Tab 4 ----
    with tab4:
        st.subheader("Taxa de sucesso sob condições reais de captura")
        fig = px.bar(
            condicoes,
            x="taxa_sucesso",
            y="condicao",
            orientation="h",
            color="taxa_sucesso",
            color_continuous_scale="Greens",
            text=condicoes["taxa_sucesso"].map(lambda v: f"{v*100:.0f}%"),
            title="Impacto de iluminação, distância e orientação por áudio",
        )
        fig.update_layout(xaxis_tickformat=".0%", coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

        # Destaque acessibilidade
        com = float(
            condicoes.loc[
                condicoes["condicao"].str.contains("Com orientação"), "taxa_sucesso"
            ].iloc[0]
        )
        sem = float(
            condicoes.loc[
                condicoes["condicao"].str.contains("Sem orientação"), "taxa_sucesso"
            ].iloc[0]
        )
        ganho = (com - sem) * 100
        st.info(
            f"**Resultado de acessibilidade:** orientação por áudio/vibração elevou a "
            f"taxa de captura bem-sucedida em cerca de **{ganho:.0f} pontos percentuais** "
            f"({sem*100:.0f}% → {com*100:.0f}%)."
        )

    # ---- Tab 5 ----
    with tab5:
        st.subheader("Estudo de ablação (o que cada módulo agrega)")
        fig = px.line(
            ablation,
            x="variante",
            y="acuracia",
            markers=True,
            title="Ganho acumulado de acurácia",
            color_discrete_sequence=["#10B981"],
        )
        fig.update_layout(yaxis_tickformat=".0%", xaxis_tickangle=-20)
        st.plotly_chart(fig, use_container_width=True)

        col_a, col_b = st.columns(2)
        with col_a:
            fig = px.bar(
                ablation,
                x="variante",
                y="tempo_s",
                color_discrete_sequence=["#059669"],
                title="Tempo médio por variante (s)",
            )
            fig.update_layout(xaxis_tickangle=-20)
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            fig = go.Figure()
            fig.add_trace(
                go.Bar(
                    name="p50",
                    x=latencia["etapa"],
                    y=latencia["p50_ms"],
                    marker_color="#34D399",
                )
            )
            fig.add_trace(
                go.Bar(
                    name="p95",
                    x=latencia["etapa"],
                    y=latencia["p95_ms"],
                    marker_color="#047857",
                )
            )
            fig.update_layout(
                barmode="group",
                title="Latência do pipeline (ms)",
                yaxis_title="ms",
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            "**Interpretação:** a API Gemini domina a latência; compressão e fallback "
            "melhoram robustez com custo moderado de tempo."
        )

    # ---- Tab 6 ----
    with tab6:
        st.subheader("Histórico de experimentos")
        fig = px.scatter(
            historico,
            x="data",
            y="acuracia",
            size="n_imagens",
            color="protocolo",
            hover_data=["experimento_id", "observacao"],
            color_discrete_sequence=PALETTE,
            title="Evolução dos experimentos ao longo do tempo",
        )
        fig.update_layout(yaxis_tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            historico.sort_values("data"),
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Baixar histórico (CSV)",
            data=historico.to_csv(index=False).encode("utf-8"),
            file_name="historico_experimentos_braillecode.csv",
            mime="text/csv",
        )

    st.divider()
    st.caption(
        "BrailleCode — painel gerado para apresentação de pesquisa. "
        "Pasta: painel_analitico/"
    )


if __name__ == "__main__":
    main()
