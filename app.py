"""Como o Brasil trocou o 2G pelo 4G? App em Streamlit com dados da Anatel."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

CSV = Path(__file__).parent / "br_anatel_telefonia_movel_ddd.csv"
AZUL, CINZA, CINZA_ESCURO, TEXTO = "#1E79AE", "#B3B3B3", "#7A7A7A", "#595959"
SINAIS = ["2G", "3G", "4G"]
CORES = [CINZA_ESCURO, CINZA, AZUL]
ESPACO_ROTULOS = 6  # distância mínima entre rótulos, em pontos percentuais
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def br(valor: float, casas: int = 1) -> str:
    """Formata com ponto de milhar e vírgula decimal."""
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def mes_ano(data: pd.Timestamp) -> str:
    return f"{MESES[data.month - 1]}/{data.year}"


def formatar_linhas(total: float) -> str:
    return f"{br(total / 1e6)} mi" if total >= 1e6 else f"{br(total / 1e3, 0)} mil"


@st.cache_data
def carregar() -> pd.DataFrame:
    df = pd.read_csv(CSV)
    # Mesma correção do notebook: a base troca a UF destes DDDs em parte da série
    df.loc[df["ddd"].isin([47, 49]), "sigla_uf"] = "SC"
    df.loc[df["ddd"] == 61, "sigla_uf"] = "DF"
    df["data"] = pd.to_datetime({"year": df["ano"], "month": df["mes"], "day": 1})
    return df.groupby(["sigla_uf", "data", "sinal"], as_index=False)["acessos"].sum()


def linhas_por_mes(df: pd.DataFrame, uf: str) -> pd.DataFrame:
    """Linhas ativas em cada mês (índice) por sinal (colunas). Nunca soma meses."""
    recorte = df if uf == "Brasil" else df[df["sigla_uf"] == uf]
    tabela = recorte.pivot_table(index="data", columns="sinal", values="acessos",
                                 aggfunc="sum", fill_value=0)
    for sinal in SINAIS:
        if sinal not in tabela:
            tabela[sinal] = 0
    return tabela


def posicao_rotulos(valores: pd.Series) -> pd.Series:
    """Afasta os rótulos do fim das linhas quando elas terminam juntas."""
    y = valores.sort_values().copy()
    for i in range(1, len(y)):
        y.iloc[i] = max(y.iloc[i], y.iloc[i - 1] + ESPACO_ROTULOS)
    return y


def grafico(participacao: pd.DataFrame) -> alt.LayerChart:
    inicio, fim = participacao.index[0], participacao.index[-1]
    longo = participacao.reset_index().melt("data", var_name="sinal", value_name="pct")

    largura_rotulo = pd.DateOffset(months=32)
    x = alt.X("data:T", title=None,
              scale=alt.Scale(domain=[inicio.isoformat(), (fim + largura_rotulo).isoformat()]),
              axis=alt.Axis(format="%Y", values=[f"{a}-01-01T00:00:00" for a in range(2010, 2022, 2)],
                            grid=False, ticks=False, labelColor=TEXTO, domainColor=CINZA))
    y = alt.Y("pct:Q", title=None, scale=alt.Scale(domain=[0, 105], nice=False),
              axis=alt.Axis(values=[0, 25, 50, 75, 100], labelExpr="datum.value + '%'",
                            grid=False, ticks=False, domain=False, labelColor=TEXTO))
    cor = alt.Color("sinal:N", scale=alt.Scale(domain=SINAIS, range=CORES), legend=None)

    linhas = [
        alt.Chart(longo[longo["sinal"] == s]).mark_line(strokeWidth=4 if s == "4G" else 2)
        .encode(x=x, y=y, color=cor) for s in SINAIS
    ]

    # Passar o mouse: linha vertical e os três valores do mês
    largo = participacao.reset_index()
    largo["mes"] = largo["data"].map(mes_ano)
    for sinal in SINAIS:
        largo[f"t{sinal}"] = largo[sinal].map(lambda v: f"{br(v)}%")
    hover = alt.selection_point(fields=["data"], nearest=True, on="pointerover",
                                empty=False, clear="pointerout")
    regua = alt.Chart(largo).mark_rule(color=CINZA).encode(
        x=x, opacity=alt.condition(hover, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("mes:N", title="Mês")]
        + [alt.Tooltip(f"t{s}:N", title=s) for s in reversed(SINAIS)],
    ).add_params(hover)

    ultimo = participacao.iloc[-1]
    rotulos = pd.DataFrame({"sinal": SINAIS, "data": fim, "pct": ultimo[SINAIS].values,
                            "y_rotulo": posicao_rotulos(ultimo)[SINAIS].values})
    rotulos["texto"] = [f"{s}  {br(v)}%" for s, v in zip(rotulos["sinal"], rotulos["pct"])]
    pontos = alt.Chart(rotulos).mark_circle(size=70, opacity=1).encode(x=x, y="pct:Q", color=cor)
    textos = [
        alt.Chart(rotulos[rotulos["sinal"] == s]).mark_text(
            align="left", dx=8, fontSize=13,
            fontWeight="bold" if s == "4G" else "normal", color=AZUL if s == "4G" else TEXTO,
        ).encode(x=x, y="y_rotulo:Q", text="texto:N") for s in SINAIS
    ]
    # A folga à direita evita cortar o rótulo do 4G em telas estreitas
    return (
        alt.layer(*linhas, regua, pontos, *textos)
        .properties(height=420, padding={"left": 5, "right": 20, "top": 5, "bottom": 5})
        .configure_view(stroke=None)
    )


def main() -> None:
    st.set_page_config(page_title="Como o Brasil trocou o 2G pelo 4G?", layout="wide")
    st.title("Como o Brasil trocou o 2G pelo 4G?")

    df = carregar()
    uf = st.selectbox("UF", ["Brasil"] + sorted(df["sigla_uf"].unique()))

    linhas = linhas_por_mes(df, uf)
    total = linhas.sum(axis=1)
    participacao = linhas[SINAIS].div(total, axis=0) * 100
    inicio, fim = linhas.index[0], linhas.index[-1]
    share_4g = participacao["4G"].iloc[-1]
    variacao = (total.iloc[-1] / total.iloc[0] - 1) * 100

    c1, c2, c3 = st.columns(3)
    c1.metric(f"Participação do 4G ({mes_ano(fim)})", f"{br(share_4g)}%")
    c2.metric(f"Total de linhas ({mes_ano(fim)})", formatar_linhas(total.iloc[-1]))
    c3.metric(f"Variação do total desde {mes_ano(inicio)}",
              f"{'+' if variacao >= 0 else '−'}{br(abs(variacao))}%",
              help=f"Linhas ativas em {mes_ano(fim)} contra {mes_ano(inicio)}. "
                   "Compara dois meses, sem somar meses, porque acessos é estoque.")

    st.subheader(f"{uf}: o 4G chegou a {br(share_4g, 0)}% dos acessos em {mes_ano(fim)}")
    st.altair_chart(grafico(participacao), width="stretch")
    st.caption(
        "Participação de cada tecnologia nas linhas ativas do mês (total inclui 1G e M2M). "
        "O salto do 2G em jan/2019 coincide com o fim da categoria M2M na base. "
        "A UF dos DDDs 47, 49 (SC) e 61 (DF) foi corrigida. Fonte: Anatel, via Base dos Dados."
    )
    with st.expander("Ver tabela"):
        tabela = participacao.iloc[::-1].map(lambda v: f"{br(v)}%")
        tabela.index = [mes_ano(d) for d in tabela.index]
        st.dataframe(tabela, width="stretch")


main()
