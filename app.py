"""Como o Brasil trocou o 2G pelo 4G? App em Streamlit com dados da Anatel.

Regra de leitura: `acessos` é estoque (linhas ativas no mês). Nada aqui soma meses.
"""

import json
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

CSV = Path(__file__).parent / "br_anatel_telefonia_movel_ddd.csv"
REPO = "https://github.com/rodrigo-reboucas/dados-anatel"
GEOJSON = (
    "https://raw.githubusercontent.com/codeforgermany/click_that_hood/"
    "48ba05ad4c6969e3b3c25735492169227ae411f1/public/data/brazil-states.geojson"
)

AZUL, CINZA, CINZA_CLARO, CINZA_FUNDO = "#1E79AE", "#9A9A9A", "#C9C9C9", "#EDEDED"
TEXTO, TITULO = "#595959", "#262626"
CORES = {"4G": AZUL, "3G": CINZA_CLARO, "2G": CINZA, "M2M": CINZA_FUNDO}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
SEM_BARRA = {"displayModeBar": False, "scrollZoom": False}
PASSO_GRADE = 0.05  # graus; menos de 1 pixel no tamanho em que o mapa aparece


# ---------- Formatação ----------

def br(valor: float, casas: int = 1) -> str:
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def pct(valor: float) -> str:
    return "0%" if valor == 0 else f"{br(valor)}%"


def mes_ano(data: pd.Timestamp) -> str:
    return f"{MESES[data.month - 1]}/{data.year}"


# ---------- Dados ----------

@st.cache_data
def carregar() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Linhas ativas por mês e sinal: Brasil (índice data) e UFs (índice sigla_uf, data)."""
    df = pd.read_csv(CSV)
    # Mesma correção do notebook: a base troca a UF destes DDDs em parte da série
    df.loc[df["ddd"].isin([47, 49]), "sigla_uf"] = "SC"
    df.loc[df["ddd"] == 61, "sigla_uf"] = "DF"
    df["data"] = pd.to_datetime({"year": df["ano"], "month": df["mes"], "day": 1})
    ufs = df.groupby(["sigla_uf", "data", "sinal"])["acessos"].sum().unstack(fill_value=0)
    return ufs.groupby(level="data").sum(), ufs


def participacao(linhas: pd.DataFrame) -> pd.DataFrame:
    """% de cada sinal no total de linhas do mesmo mês."""
    return linhas.div(linhas.sum(axis=1), axis=0) * 100


def simplificar(anel: list) -> list:
    """Encaixa os pontos numa grade. Vizinhos usam a mesma grade, então não abrem frestas."""
    saida = []
    for lon, lat in (ponto[:2] for ponto in anel):
        ponto = [round(round(lon / PASSO_GRADE) * PASSO_GRADE, 2),
                 round(round(lat / PASSO_GRADE) * PASSO_GRADE, 2)]
        if not saida or ponto != saida[-1]:
            saida.append(ponto)
    return saida


@st.cache_data(show_spinner="Carregando o mapa...")
def carregar_geojson() -> dict:
    with urlopen(GEOJSON, timeout=10) as resposta:
        geo = json.load(resposta)
    feicoes = []
    for feicao in geo["features"]:
        geometria = feicao["geometry"]
        poligonos = geometria["coordinates"]
        if geometria["type"] == "Polygon":
            poligonos = [poligonos]
        simples = []
        for poligono in poligonos:
            # Ilhas menores que a grade viram menos de 4 pontos e saem
            aneis = [anel for anel in map(simplificar, poligono) if len(anel) >= 4]
            if aneis:
                simples.append(aneis)
        feicoes.append({
            "type": "Feature",
            "id": feicao["properties"]["sigla"],
            "properties": {"nome": feicao["properties"]["name"]},
            "geometry": {"type": "MultiPolygon", "coordinates": simples},
        })
    return {"type": "FeatureCollection", "features": feicoes}


# ---------- Gráficos ----------

def estilo(fig: go.Figure, altura: int, **margem) -> go.Figure:
    fig.update_layout(
        height=altura, showlegend=False, separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Source Sans, Source Sans Pro, sans-serif", "color": TEXTO, "size": 14},
        margin={"l": 45, "r": 85, "t": 20, "b": 30, **margem},
        hoverlabel={"bgcolor": "white", "font": {"color": TITULO}},
    )
    fig.update_xaxes(showgrid=False, zeroline=False, tickformat="%Y", fixedrange=True,
                     linecolor=CINZA_CLARO, tickvals=[f"{a}-01-01" for a in range(2010, 2022, 2)])
    fig.update_yaxes(showgrid=False, zeroline=False, fixedrange=True, tickvals=[0, 25, 50, 75, 100],
                     ticktext=["0% ", "25% ", "50% ", "75% ", "100% "])
    return fig


def primeiro_mes(condicao: pd.Series) -> pd.Timestamp:
    return condicao[condicao].index[0]


def grafico_areas(share: pd.DataFrame) -> go.Figure:
    fim = share.index[-1]
    meses = [mes_ano(d) for d in share.index]
    fig = go.Figure()
    base = 0.0
    for sinal in ["4G", "3G", "2G", "M2M"]:
        fig.add_scatter(
            x=share.index, y=share[sinal], name=sinal, stackgroup="total", mode="lines",
            line={"width": 1, "color": "white"}, fillcolor=CORES[sinal],
            customdata=list(zip(meses, map(pct, share[sinal]))),
            hovertemplate=f"{sinal}: %{{customdata[1]}} em %{{customdata[0]}}<extra></extra>",
        )
        valor = share[sinal].iloc[-1]
        if sinal != "M2M":
            fig.add_annotation(
                x=fim, y=base + valor / 2, text=f"<b>{sinal}</b> {pct(valor)}", showarrow=False,
                xanchor="left", xshift=6,
                font={"color": AZUL if sinal == "4G" else TEXTO, "size": 16 if sinal == "4G" else 14},
            )
        base += valor
    # M2M só existe em parte da série, então o rótulo vai dentro da faixa
    pico_m2m = share["M2M"].idxmax() - pd.DateOffset(months=4)
    fig.add_annotation(x=pico_m2m, y=100 - share["M2M"].asof(pico_m2m) / 2, text="M2M",
                       showarrow=False, font={"size": 11})

    cruzamentos = [
        (primeiro_mes(share["3G"] > share["2G"]), "3G passa 2G",
         "o 3G vira a<br>rede principal", "right"),
        (primeiro_mes(share["4G"] > share["3G"]), "4G passa 3G",
         "a segunda troca,<br>{anos} anos depois", "left"),
    ]
    anos = round((cruzamentos[1][0] - cruzamentos[0][0]).days / 365.25)
    for data, titulo, frase, ancora in cruzamentos:
        fig.add_shape(type="line", x0=data, x1=data, y0=0, y1=104,
                      line={"color": TITULO, "width": 1.5, "dash": "dot"})
        fig.add_annotation(
            x=data, y=104, showarrow=False, xanchor=ancora, yanchor="bottom", align=ancora,
            text=f"<b>{mes_ano(data)}: {titulo}</b><br>{frase.format(anos=anos)}",
            font={"color": TITULO, "size": 13},
        )
    fig.update_yaxes(range=[0, 105])
    fig.update_xaxes(range=[share.index[0], fim])
    return estilo(fig, 500, t=75)


def grafico_mapa(share_4g: pd.Series, geo: dict, mes: str) -> go.Figure:
    nomes = {f["id"]: f["properties"]["nome"] for f in geo["features"]}
    fig = go.Figure(go.Choropleth(
        geojson=geo, locations=share_4g.index, z=share_4g, zmin=0, zmax=100,
        # Escala fixa de 0 a 100% para os meses serem comparáveis no slider
        colorscale=[[0, CINZA_FUNDO], [0.5, "#9CC7E0"], [0.75, AZUL], [1, "#0B2F4A"]],
        marker={"line": {"color": "white", "width": 1}},
        customdata=[(nomes[uf], pct(v), mes) for uf, v in share_4g.items()],
        hovertemplate="%{customdata[0]}: %{customdata[1]} em 4G (%{customdata[2]})<extra></extra>",
        colorbar={"tickvals": [0, 25, 50, 75, 100], "ticktext": ["0%", "25%", "50%", "75%", "100%"],
                  "thickness": 10, "len": 0.5, "outlinewidth": 0},
    ))
    fig.update_geos(visible=False, projection_type="mercator", lonaxis_range=[-74.5, -34],
                    lataxis_range=[-34.5, 6], bgcolor="rgba(0,0,0,0)")
    fig = estilo(fig, 520, l=0, r=0, t=0, b=0)
    fig.update_layout(dragmode=False)
    return fig


def grafico_comparacao(uf: str, curva_uf: pd.Series, curva_br: pd.Series) -> go.Figure:
    fim = curva_uf.index[-1]
    meses = [mes_ano(d) for d in curva_uf.index]
    fig = go.Figure()
    finais = {"Brasil": curva_br.iloc[-1], uf: curva_uf.iloc[-1]}
    folga = max(0, 7 - abs(finais[uf] - finais["Brasil"])) / 2  # evita rótulos sobrepostos
    for nome, curva, cor, espessura in [("Brasil", curva_br, CINZA, 2.5), (uf, curva_uf, AZUL, 4)]:
        fig.add_scatter(
            x=curva.index, y=curva, mode="lines", line={"color": cor, "width": espessura},
            customdata=list(zip(meses, map(pct, curva))),
            hovertemplate=f"{nome}: %{{customdata[1]}} em %{{customdata[0]}}<extra></extra>",
        )
        acima = (finais[uf] >= finais["Brasil"]) == (nome == uf)
        fig.add_annotation(
            x=fim, y=finais[nome] + (folga if acima else -folga), showarrow=False,
            xanchor="left", xshift=6, text=f"<b>{nome}</b> {pct(finais[nome])}",
            font={"color": AZUL if nome == uf else TEXTO, "size": 15},
        )
    fig.update_yaxes(range=[0, 100])
    fig.update_xaxes(range=[primeiro_mes(curva_br > 0) - pd.DateOffset(months=3), fim])
    return estilo(fig, 380, r=110)


# ---------- Seções ----------

def topo(brasil: pd.DataFrame, share: pd.DataFrame) -> None:
    inicio, fim = share.index[0], share.index[-1]
    total = brasil.sum(axis=1)
    anos = int((fim - inicio).days // 365.25)
    st.markdown(
        f"<h1 style='font-size:clamp(2.2rem,4.4vw,3.3rem);line-height:1.1;padding-bottom:.3rem'>"
        f"Em {anos} anos, o Brasil trocou de rede <span style='color:{AZUL};white-space:nowrap'>duas vezes</span></h1>"
        f"<p style='font-size:1.25rem;color:{TEXTO}'>Do 2G para o 3G, e do 3G para o 4G: "
        f"a telefonia móvel de {mes_ano(inicio)} a {mes_ano(fim)}.</p>",
        unsafe_allow_html=True,
    )
    periodo = f"{mes_ano(inicio)} → {mes_ano(fim)}"
    c1, c2, c3 = st.columns(3)
    for coluna, sinal in [(c1, "2G"), (c2, "4G")]:
        coluna.metric(f"{sinal} no total de linhas, {periodo}",
                      f"{pct(share[sinal].iloc[0])} → {pct(share[sinal].iloc[-1])}")
    c3.metric(f"Pico de linhas ativas, em {mes_ano(total.idxmax())}", f"{br(total.max() / 1e6)} mi")


def secao_areas(share: pd.DataFrame) -> None:
    st.subheader(f"O 4G ocupou o lugar das duas redes anteriores: {pct(share['4G'].iloc[-1])} "
                 f"das linhas em {mes_ano(share.index[-1])}")
    st.plotly_chart(grafico_areas(share), theme=None, config=SEM_BARRA, key="areas")
    st.caption("Participação de cada tecnologia nas linhas ativas de cada mês. M2M são linhas entre máquinas; a "
               "categoria só existe na base de jun/2012 a dez/2018, e o salto do 2G em jan/2019 coincide com seu fim.")


@st.fragment
def secao_mapa(share_uf: pd.DataFrame, share_br: pd.DataFrame) -> None:
    """Fragmento: mover o slider redesenha só o mapa, não a página."""
    titulo = st.empty()
    datas = list(share_br.index)
    data = st.select_slider("Mês", options=datas, value=datas[-1], format_func=mes_ano)
    foto = share_uf["4G"].xs(data, level="data").sort_values()
    if foto.max() == 0:
        titulo.subheader(f"Em {mes_ano(data)}, o 4G ainda não havia chegado a nenhum estado")
    else:
        com_4g = int((foto > 0).sum())
        if com_4g < len(foto):
            titulo.subheader(f"Em {mes_ano(data)}, o 4G já aparecia em {com_4g} das {len(foto)} UFs")
        else:
            titulo.subheader(f"Em {mes_ano(data)}, o 4G ia de {pct(foto.iloc[0])} ({foto.index[0]}) "
                             f"a {pct(foto.iloc[-1])} ({foto.index[-1]})")
    try:
        geo = carregar_geojson()
    except (OSError, ValueError, KeyError):
        st.warning("Não foi possível carregar o mapa agora. Os valores de cada UF estão na tabela.")
        st.dataframe(foto.iloc[::-1].map(pct).rename("4G"))
        return
    st.plotly_chart(grafico_mapa(foto, geo, mes_ano(data)), theme=None, config=SEM_BARRA, key="mapa")
    st.caption("Participação do 4G nas linhas ativas de cada UF, no mês escolhido.")


@st.fragment
def secao_estado(share_uf: pd.DataFrame, share_br: pd.DataFrame) -> None:
    st.header("Seu estado vs Brasil")
    fim = share_br.index[-1]
    foto = share_uf["4G"].xs(fim, level="data")
    posicoes = foto.rank(ascending=False, method="min").astype(int)
    ufs = sorted(foto.index)
    uf = st.selectbox("UF", ufs, index=ufs.index("SP"))
    diferenca = foto[uf] - share_br["4G"].iloc[-1]

    sentido = "acima" if diferenca >= 0 else "abaixo"
    st.subheader(f"{uf} está {br(abs(diferenca))} p.p. {sentido} da média nacional de 4G")
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Posição no ranking de 4G, {mes_ano(fim)}", f"{posicoes[uf]}º de {len(ufs)}")
    c2.metric(f"Participação do 4G em {uf}, {mes_ano(fim)}", pct(foto[uf]))
    c3.metric("Diferença para a média nacional",
              f"{'+' if diferenca >= 0 else '−'}{br(abs(diferenca))} p.p.",
              help="Média nacional: 4G sobre o total de linhas do Brasil no mesmo mês.")
    st.plotly_chart(
        grafico_comparacao(uf, share_uf["4G"].xs(uf, level="sigla_uf"), share_br["4G"]),
        theme=None, config=SEM_BARRA, key="comparacao")
    st.caption("Participação do 4G nas linhas ativas de cada mês.")


def rodape(share: pd.DataFrame) -> None:
    st.divider()
    st.caption(
        f"**Fonte:** Anatel, via Base dos Dados. Mapa: [click_that_hood]({GEOJSON}).  \n"
        f"**Limitações:** a base vai até {mes_ano(share.index[-1])}, então não inclui o 5G (lançado em jul/2022). "
        "Sem dados de população, não mede linhas por habitante. A UF dos DDDs 47 e 49 (SC) e 61 (DF) foi "
        "corrigida. Linhas são estoque: cada número é a foto de um mês, sem somar meses.  \n"
        f"**Código e análise:** [{REPO.removeprefix('https://')}]({REPO})"
    )


def main() -> None:
    st.set_page_config(page_title="Como o Brasil trocou o 2G pelo 4G?", page_icon="📶", layout="wide")
    brasil, ufs = carregar()
    share_br, share_uf = participacao(brasil), participacao(ufs)
    topo(brasil, share_br)
    secao_areas(share_br)
    secao_mapa(share_uf, share_br)
    secao_estado(share_uf, share_br)
    rodape(share_br)


main()
