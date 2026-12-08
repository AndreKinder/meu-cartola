import requests
import pandas as pd
import streamlit as st

st.set_page_config(layout="wide")
st.title("Meu Cartola ⚽")

POSICOES = {1: "GOL", 2: "LAT", 3: "ZAG", 4: "MEI", 5: "ATA", 6: "TEC"}


@st.cache_data
def nomes_dos_clubes():
    dados = requests.get("https://api.cartola.globo.com/clubes", timeout=30).json()
    return {int(k): v["abreviacao"] for k, v in dados.items()}


# ---------- Dados ----------
mercado = pd.read_csv("mercado.csv")
historico = pd.read_csv("historico.csv")
clubes = nomes_dos_clubes()
historico["posicao"] = historico["posicao_id"].map(POSICOES)
historico["adversario"] = historico["adversario_id"].map(clubes)

# Regularidade e casa/fora de cada jogador
grupo = historico.groupby("atleta_id")["pontos"]
resumo = pd.DataFrame({"desvio": grupo.std()})
resumo["media_casa"] = historico[historico["mando"] == "casa"].groupby("atleta_id")["pontos"].mean()
resumo["media_fora"] = historico[historico["mando"] == "fora"].groupby("atleta_id")["pontos"].mean()
resumo = resumo.round(2).reset_index()

jogadores = mercado.merge(resumo, on="atleta_id", how="left")
# Média de cada posição (só quem tem pelo menos 5 jogos)
regulares = jogadores[jogadores["jogos_num"] >= 5]
media_posicao = regulares.groupby("posicao")["media_num"].mean()
jogadores["media_posicao"] = jogadores["posicao"].map(media_posicao).round(2)
jogadores["acima_da_posicao"] = (jogadores["media_num"] - jogadores["media_posicao"]).round(2)
jogadores["custo_beneficio"] = (jogadores["acima_da_posicao"] / jogadores["preco_num"]).round(2)

# ---------- Filtros ----------
st.sidebar.header("Filtros")
posicoes = st.sidebar.multiselect("Posição", list(POSICOES.values()))
jogos_min = st.sidebar.slider("Mínimo de jogos", 0, 38, 10)
preco_max = st.sidebar.slider("Preço máximo (C$)", 0.0, 30.0, 30.0)
desvio_max = st.sidebar.slider("Desvio máximo (regularidade)", 0.0, 15.0, 15.0)
so_provaveis = st.sidebar.checkbox("Só prováveis", value=True)

filtro = jogadores[
    (jogadores["jogos_num"] >= jogos_min)
    & (jogadores["preco_num"] <= preco_max)
    & (jogadores["desvio"].fillna(0) <= desvio_max)
]
if posicoes:
    filtro = filtro[filtro["posicao"].isin(posicoes)]
if so_provaveis:
    filtro = filtro[filtro["status"] == "Provável"]

# ---------- Abas ----------
aba1, aba2, aba3 = st.tabs(["Jogadores", "Adversário fraco", "Valorização"])

with aba1:
    st.subheader(f"{len(filtro)} jogadores")
    colunas = ["apelido", "clube", "posicao", "preco_num", "media_num", "jogos_num",
               "desvio", "media_casa", "media_fora", "acima_da_posicao", "custo_beneficio"]
    st.dataframe(filtro[colunas].sort_values("custo_beneficio", ascending=False),
                 hide_index=True)

with aba2:
    st.write("Média de pontos que cada time **cedeu** aos jogadores de uma posição.")
    pos = st.selectbox("Posição do seu jogador", list(POSICOES.values()), index=4)
    lado = st.radio("Seu jogador joga", ["Tanto faz", "Em casa", "Fora"], horizontal=True)

    dados = historico[historico["posicao"] == pos]
    if lado == "Em casa":
        dados = dados[dados["mando"] == "casa"]
    elif lado == "Fora":
        dados = dados[dados["mando"] == "fora"]

    cedidos = (dados.groupby("adversario")["pontos"].agg(["mean", "count"])
               .round(2).reset_index()
               .rename(columns={"mean": "pontos_cedidos", "count": "amostras"})
               .sort_values("pontos_cedidos", ascending=False))
    st.dataframe(cedidos, hide_index=True)

with aba3:
    st.write("Quem mais valorizou na última rodada (respeitando os filtros ao lado).")
    colunas = ["apelido", "clube", "posicao", "preco_num", "variacao_num",
               "media_num", "jogos_num"]
    st.dataframe(filtro[colunas].sort_values("variacao_num", ascending=False),
                 hide_index=True)