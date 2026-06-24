# 🌍 Dashboard Analítico: A Evolução do Desenvolvimento Humano Global

> Exercício de certificação — Python Data Visualization

## Sobre o projeto

Dashboard interativo que conta a história de como **saúde**, **riqueza** e **população**
se transformaram em 142 países entre 1952 e 2007, usando dados do **Gapminder**.

Inspirado nos trabalhos de **Hans Rosling**, o projeto aplica técnicas de storytelling visual
para revelar padrões de convergência e desigualdade no desenvolvimento humano global.

## Fonte dos dados

| Item | Detalhe |
|------|---------|
| Dataset | **Gapminder** |
| Acesso | `plotly.express.data.gapminder()` (embutido na biblioteca) |
| Período | 1952 – 2007 (a cada 5 anos) |
| Variáveis | País, continente, ano, expectativa de vida, população, PIB per capita |
| Países | 142 |

## Visualizações

| # | Tipo | Biblioteca | Descrição |
|---|------|-----------|-----------|
| 1 | Heatmap | **Seaborn** | Correlações entre expectativa de vida, PIB e população |
| 2 | Linha | **Matplotlib** | Expectativa de vida por continente ao longo do tempo |
| 3 | Box + Strip | **Seaborn** | Distribuição da expectativa de vida por continente |
| 4 | Bubble animado | **Plotly** | PIB × Expectativa de vida × População (Hans Rosling) |
| 5 | Coroplético | **Plotly** | Mapa mundial de expectativa de vida |
| 6 | Barras horizontais | **Plotly** | Top 10 países por PIB per capita |

## Requisitos

- Python 3.10+
- Dependências listadas em `requirements.txt`

## Como executar

```bash
# 1. Clone o repositório
git clone <url-do-repo>
cd dashboard-gapminder

# 2. Crie e ative um ambiente virtual
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute o dashboard
streamlit run app.py
```

O dashboard abrirá automaticamente em `http://localhost:8501`.

## Estrutura do projeto

```
dashboard-gapminder/
├── app.py            # Dashboard Streamlit (6 visualizações + narrativa)
├── README.md         # Este arquivo
└── requirements.txt  # Dependências Python
```

## Limpeza dos dados

O pipeline de limpeza (dentro de `load_data()` em `app.py`) realiza:

1. **Verificação de nulos** — assert garante integridade
2. **Tipagem explícita** — `int`, `int64`, `float`
3. **Remoção de outliers** — z-score > 3σ por ano no PIB per capita

## Principais insights

- Expectativa de vida global subiu ~18 anos em 55 anos
- Forte correlação (≈ 0,58) entre PIB per capita e expectativa de vida
- Ásia protagonizou a maior transformação histórica
- África ainda apresenta maior dispersão e menor média
- Tamanho da população não prediz prosperidade
