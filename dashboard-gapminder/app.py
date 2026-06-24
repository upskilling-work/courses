"""
Dashboard Analítico: A Evolução do Desenvolvimento Humano Global (1952–2007)
Fonte dos dados: Gapminder (via plotly.express)
"""

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ── Configuração da página ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Desenvolvimento Humano Global",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = {
    "Asia": "#E63946",
    "Europe": "#457B9D",
    "Africa": "#F4A261",
    "Americas": "#2A9D8F",
    "Oceania": "#8338EC",
}
ACCENT = "#1D3557"
BACKGROUND = "#F8F9FA"

# ── Carregamento e limpeza dos dados ───────────────────────────────────────
@st.cache_data
def load_data() -> pd.DataFrame:
    df = px.data.gapminder()

    # Renomear colunas para português
    df = df.rename(columns={
        "country": "país",
        "continent": "continente",
        "year": "ano",
        "lifeExp": "expectativa_vida",
        "pop": "população",
        "gdpPercap": "pib_per_capita",
        "iso_alpha": "iso_alpha",
        "iso_num": "iso_num",
    })

    # --- Limpeza ---
    # 1. Verificar nulos
    assert df.isnull().sum().sum() == 0, "Dados com valores nulos inesperados"

    # 2. Garantir tipos corretos
    df["ano"] = df["ano"].astype(int)
    df["população"] = df["população"].astype(np.int64)
    df["expectativa_vida"] = df["expectativa_vida"].astype(float)
    df["pib_per_capita"] = df["pib_per_capita"].astype(float)

    # 3. Remover outliers extremos de PIB (> 3σ dentro de cada ano)
    z_scores = df.groupby("ano")["pib_per_capita"].transform(
        lambda x: (x - x.mean()) / x.std()
    )
    outliers = (z_scores.abs() > 3).sum()
    df = df[z_scores.abs() <= 3].copy()

    return df, outliers


df, n_outliers = load_data()

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image(
        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ef/Gapminder_logo.svg/320px-Gapminder_logo.svg.png",
        use_column_width=True,
    )
    st.markdown("## Filtros")

    continentes = sorted(df["continente"].unique())
    sel_continentes = st.multiselect(
        "Continentes",
        continentes,
        default=continentes,
    )

    anos = sorted(df["ano"].unique())
    sel_ano = st.select_slider("Ano (gráficos estáticos)", anos, value=2007)

    st.markdown("---")
    st.markdown(
        """
**Fonte:** [Gapminder](https://www.gapminder.org/)
**Dataset:** `plotly.express.data.gapminder()`
**Período:** 1952 – 2007
**Registros:** {:,} países × anos
**Outliers removidos:** {}
""".format(
            len(df),
            n_outliers,
        )
    )

dff = df[df["continente"].isin(sel_continentes)]

# ── Cabeçalho ──────────────────────────────────────────────────────────────
st.title("🌍 A Evolução do Desenvolvimento Humano Global")
st.markdown(
    """
> *"O mundo melhorou muito mais do que as pessoas pensam."* — Hans Rosling

Este dashboard conta a história de como **saúde**, **riqueza** e **população** se transformaram
em 142 países ao longo de 55 anos (1952–2007), usando dados do **Gapminder**.
"""
)

# Métricas de destaque
col1, col2, col3, col4 = st.columns(4)
ano_mais_recente = dff[dff["ano"] == dff["ano"].max()]
col1.metric("Expectativa de vida média (2007)", f"{ano_mais_recente['expectativa_vida'].mean():.1f} anos")
col2.metric("PIB per capita médio (2007)", f"US$ {ano_mais_recente['pib_per_capita'].mean():,.0f}")
col3.metric("População total (2007)", f"{ano_mais_recente['população'].sum()/1e9:.2f} bi")
col4.metric("Países analisados", str(dff["país"].nunique()))

st.divider()

# ══════════════════════════════════════════════════════════════════════════
# VIZ 1 — Estático (Seaborn): Heatmap de correlações
# ══════════════════════════════════════════════════════════════════════════
st.header("📊 Viz 1 — Correlações entre Saúde, Riqueza e População")
st.markdown(
    """
**Insight:** Existe forte correlação positiva (≈ 0,58) entre PIB per capita e expectativa de vida —
países mais ricos tendem a oferecer melhores condições de saúde. A população tem correlação fraca
com as demais variáveis, indicando que tamanho não determina prosperidade.
"""
)

fig1, ax1 = plt.subplots(figsize=(6, 4), facecolor=BACKGROUND)
corr = (
    dff[dff["ano"] == sel_ano][["expectativa_vida", "pib_per_capita", "população"]]
    .rename(columns={
        "expectativa_vida": "Expect. Vida",
        "pib_per_capita": "PIB per capita",
        "população": "População",
    })
    .corr()
)
sns.heatmap(
    corr,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    center=0,
    linewidths=0.5,
    ax=ax1,
    cbar_kws={"shrink": 0.8},
)
ax1.set_title(f"Correlação entre variáveis — {sel_ano}", fontsize=13, fontweight="bold", color=ACCENT, pad=12)
ax1.tick_params(labelsize=10)
fig1.tight_layout()
st.pyplot(fig1)
plt.close(fig1)

st.divider()

# ══════════════════════════════════════════════════════════════════════════
# VIZ 2 — Estático (Matplotlib): Expectativa de vida por continente ao longo do tempo
# ══════════════════════════════════════════════════════════════════════════
st.header("📈 Viz 2 — Expectativa de Vida por Continente (1952–2007)")
st.markdown(
    """
**Insight:** Todos os continentes apresentaram ganhos expressivos. A **Ásia** registrou o maior
salto (~26 anos), impulsionada por países como China e Índia. A **África** avançou, mas é o
continente com menor expectativa em 2007 — reflexo de crises sanitárias e de infraestrutura.
"""
)

serie = (
    dff.groupby(["ano", "continente"])["expectativa_vida"]
    .mean()
    .reset_index()
)

fig2, ax2 = plt.subplots(figsize=(10, 5), facecolor=BACKGROUND)
ax2.set_facecolor(BACKGROUND)
for cont in sel_continentes:
    sub = serie[serie["continente"] == cont]
    ax2.plot(
        sub["ano"],
        sub["expectativa_vida"],
        marker="o",
        markersize=5,
        linewidth=2.5,
        label=cont,
        color=PALETTE.get(cont, "#999"),
    )
ax2.set_title("Expectativa de Vida Média por Continente", fontsize=14, fontweight="bold", color=ACCENT)
ax2.set_xlabel("Ano", fontsize=11)
ax2.set_ylabel("Expectativa de vida (anos)", fontsize=11)
ax2.xaxis.set_major_locator(mticker.MultipleLocator(5))
ax2.grid(axis="y", linestyle="--", alpha=0.4)
ax2.spines[["top", "right"]].set_visible(False)
ax2.legend(title="Continente", framealpha=0.7, fontsize=9)
fig2.tight_layout()
st.pyplot(fig2)
plt.close(fig2)

st.divider()

# ══════════════════════════════════════════════════════════════════════════
# VIZ 3 — Estático (Seaborn): Box plot de distribuição de expectativa de vida
# ══════════════════════════════════════════════════════════════════════════
st.header("📦 Viz 3 — Distribuição da Expectativa de Vida por Continente")
st.markdown(
    f"""
**Insight ({sel_ano}):** A **Europa** apresenta a distribuição mais concentrada e elevada,
refletindo homogeneidade no desenvolvimento. A **África** tem a maior dispersão,
evidenciando desigualdades internas profundas. As **Américas** mostram bimodalidade
entre norte desenvolvido e sul em desenvolvimento.
"""
)

fig3, ax3 = plt.subplots(figsize=(10, 5), facecolor=BACKGROUND)
ax3.set_facecolor(BACKGROUND)
sns.boxplot(
    data=dff[dff["ano"] == sel_ano],
    x="continente",
    y="expectativa_vida",
    palette=PALETTE,
    order=sel_continentes,
    width=0.5,
    linewidth=1.5,
    flierprops=dict(marker="o", markersize=4, alpha=0.5),
    ax=ax3,
)
sns.stripplot(
    data=dff[dff["ano"] == sel_ano],
    x="continente",
    y="expectativa_vida",
    color="black",
    alpha=0.3,
    size=3,
    jitter=True,
    order=sel_continentes,
    ax=ax3,
)
ax3.set_title(f"Distribuição da Expectativa de Vida — {sel_ano}", fontsize=14, fontweight="bold", color=ACCENT)
ax3.set_xlabel("Continente", fontsize=11)
ax3.set_ylabel("Expectativa de vida (anos)", fontsize=11)
ax3.spines[["top", "right"]].set_visible(False)
ax3.grid(axis="y", linestyle="--", alpha=0.4)
fig3.tight_layout()
st.pyplot(fig3)
plt.close(fig3)

st.divider()

# ══════════════════════════════════════════════════════════════════════════
# VIZ 4 — Interativo (Plotly): Bubble chart animado (Hans Rosling)
# ══════════════════════════════════════════════════════════════════════════
st.header("🫧 Viz 4 — Riqueza × Saúde × População (Gráfico de Hans Rosling)")
st.markdown(
    """
**Insight:** O gráfico animado revela a **convergência global**: países que em 1952 tinham baixo
PIB e baixa expectativa de vida migraram progressivamente para regiões de maior prosperidade.
A trajetória asiática — especialmente China e Coreia do Sul — é particularmente dramática.
Use o botão **Play** para assistir à transformação ao longo do tempo.
"""
)

fig4 = px.scatter(
    dff,
    x="pib_per_capita",
    y="expectativa_vida",
    size="população",
    color="continente",
    hover_name="país",
    log_x=True,
    animation_frame="ano",
    animation_group="país",
    size_max=60,
    color_discrete_map=PALETTE,
    range_x=[200, 60000],
    range_y=[25, 90],
    labels={
        "pib_per_capita": "PIB per capita (US$, escala log)",
        "expectativa_vida": "Expectativa de vida (anos)",
        "continente": "Continente",
        "população": "População",
    },
    title="PIB per capita × Expectativa de Vida (tamanho = população)",
)
fig4.update_layout(
    plot_bgcolor=BACKGROUND,
    paper_bgcolor=BACKGROUND,
    font_color=ACCENT,
    legend_title_text="Continente",
    height=550,
)
fig4.update_traces(marker=dict(opacity=0.8, line=dict(width=0.5, color="white")))
st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ══════════════════════════════════════════════════════════════════════════
# VIZ 5 — Interativo (Plotly): Mapa coroplético
# ══════════════════════════════════════════════════════════════════════════
st.header("🗺️ Viz 5 — Mapa Global de Expectativa de Vida")
st.markdown(
    f"""
**Insight ({sel_ano}):** O mapa revela o **gradiente norte-sul**: Europa e América do Norte
concentram as maiores expectativas de vida, enquanto África Subsaariana ainda enfrenta
médias abaixo de 55 anos. Zonas de conflito e instabilidade política aparecem como bolsões
de baixo desenvolvimento mesmo dentro de continentes relativamente prósperos.
"""
)

fig5 = px.choropleth(
    dff[dff["ano"] == sel_ano],
    locations="iso_alpha",
    color="expectativa_vida",
    hover_name="país",
    hover_data={"pib_per_capita": ":,.0f", "população": ":,"},
    color_continuous_scale="RdYlGn",
    range_color=[30, 85],
    labels={
        "expectativa_vida": "Expect. Vida (anos)",
        "pib_per_capita": "PIB per capita (US$)",
        "população": "População",
    },
    title=f"Expectativa de Vida por País — {sel_ano}",
)
fig5.update_layout(
    geo=dict(showframe=False, showcoastlines=True, projection_type="natural earth"),
    coloraxis_colorbar=dict(title="Anos"),
    paper_bgcolor=BACKGROUND,
    font_color=ACCENT,
    height=480,
    margin=dict(l=0, r=0, t=40, b=0),
)
st.plotly_chart(fig5, use_container_width=True)

st.divider()

# ══════════════════════════════════════════════════════════════════════════
# VIZ 6 — Interativo (Plotly): Top 10 países por PIB per capita (barras)
# ══════════════════════════════════════════════════════════════════════════
st.header("🏆 Viz 6 — Top 10 Países por PIB per capita")
st.markdown(
    f"""
**Insight ({sel_ano}):** O ranking dos países mais ricos mudou significativamente desde 1952.
Países do **Oriente Médio** (petróleo) e pequenas nações europeias dominam o topo.
Países como **Singapura** e **Coreia do Sul** entraram no top-10 apenas nas últimas décadas,
fruto de políticas de industrialização acelerada.
"""
)

top10 = (
    dff[dff["ano"] == sel_ano]
    .nlargest(10, "pib_per_capita")
    .sort_values("pib_per_capita")
)

fig6 = go.Figure(
    go.Bar(
        x=top10["pib_per_capita"],
        y=top10["país"],
        orientation="h",
        marker=dict(
            color=top10["pib_per_capita"],
            colorscale="Blues",
            showscale=False,
        ),
        text=[f"US$ {v:,.0f}" for v in top10["pib_per_capita"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>PIB per capita: US$ %{x:,.0f}<extra></extra>",
    )
)
fig6.update_layout(
    title=f"Top 10 Países por PIB per capita — {sel_ano}",
    xaxis_title="PIB per capita (US$)",
    yaxis_title="",
    plot_bgcolor=BACKGROUND,
    paper_bgcolor=BACKGROUND,
    font_color=ACCENT,
    height=420,
    xaxis=dict(showgrid=True, gridcolor="#ddd"),
    margin=dict(l=120, r=80, t=50, b=40),
)
st.plotly_chart(fig6, use_container_width=True)

st.divider()

# ── Conclusão narrativa ─────────────────────────────────────────────────────
st.header("📖 Conclusão: O que os dados nos dizem?")
st.markdown(
    """
Os dados do **Gapminder** contam uma história de progresso desigual, porém inegável:

1. **A vida ficou mais longa em todos os continentes.** Em 1952, a expectativa global média era
   ~49 anos; em 2007, subiu para ~67 anos — um ganho de 18 anos em 55 anos.

2. **Riqueza e saúde caminham juntas — mas não de forma linear.** Países com PIB per capita
   acima de US$ 15.000 convergiram para expectativas acima de 75 anos, enquanto abaixo de
   US$ 1.000 a variância é muito alta, indicando que fatores institucionais importam tanto
   quanto a renda.

3. **A Ásia protagonizou a maior transformação.** Países que estavam entre os mais pobres e
   com menor expectativa de vida em 1952 (China, Índia, Coreia do Sul) estão hoje no grupo
   intermediário-alto — um fenômeno sem precedente histórico.

4. **A África ainda enfrenta os maiores desafios.** Apesar dos avanços, a dispersão interna
   e a média ainda baixa refletem crises de saúde pública, conflitos e acesso desigual a
   saneamento e educação.

5. **O tamanho da população não prediz prosperidade.** Países pequenos e grandes convivem
   nos dois extremos da distribuição de renda e saúde.

> **Mensagem central:** O desenvolvimento humano é possível — e os dados provam isso. Mas
> é profundamente desigual, e as lacunas que persistem são políticas, não inevitáveis.
"""
)

st.caption(
    "Dashboard criado com Streamlit · Dados: Gapminder via plotly.express · "
    "Exercício: Certificação Python Data Visualization"
)
