# Painel Analítico — BrailleCode

Dashboard interativo com gráficos de **testes, validação, treinamento, ablação e latência** para subsidiar a apresentação da pesquisa.

## Como abrir (amanhã)

```bash
cd painel_analitico
pip install -r requirements.txt
python gerar_dados.py
streamlit run app.py
```

O navegador abre em `http://localhost:8501`.

## Abas do painel

1. **Comparação de abordagens** — OCR local × Braille OpenCV × Gemini × Híbrido  
2. **Validação por bloco** — acurácia/precisão/recall + matriz de confusão  
3. **Treinamento** — curvas de loss e acurácia (treino vs validação)  
4. **Captura & acessibilidade** — impacto de luz, distância e áudio-guia  
5. **Ablação & latência** — o que cada módulo agrega + tempos do pipeline  
6. **Experimentos** — histórico e download CSV  

## Importante para a banca

Os CSVs iniciais são **ilustrativos e reproduzíveis** (`seed=42`), no formato certo para a pesquisa.  
Quando houver protocolo experimental real, substitua os arquivos em `dados/` ou rode um novo gerador com os números medidos.

## Arquivos

| Arquivo | Função |
|---|---|
| `app.py` | Dashboard Streamlit + Plotly |
| `gerar_dados.py` | Gera/atualiza CSVs |
| `dados/*.csv` | Base dos gráficos |
| `requirements.txt` | Dependências |
