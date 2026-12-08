import requests
import pandas as pd

URL = "https://api.cartola.globo.com/atletas/mercado"

dados = requests.get(URL, timeout=30).json()

atletas = dados.get("atletas", [])
print("Jogadores recebidos:", len(atletas))

if not atletas:
    print("A API não devolveu jogadores (normal na entressafra).")
else:
    # Dicionários para trocar os números (ids) por nomes
    clubes = {int(k): v["abreviacao"] for k, v in dados["clubes"].items()}
    posicoes = {int(k): v["abreviacao"].upper() for k, v in dados["posicoes"].items()}
    status = {int(k): v["nome"] for k, v in dados["status"].items()}

    tabela = pd.DataFrame(atletas)
    tabela["clube"] = tabela["clube_id"].map(clubes)
    tabela["posicao"] = tabela["posicao_id"].map(posicoes)
    tabela["status"] = tabela["status_id"].map(status)

    colunas = ["atleta_id", "clube_id", "apelido", "clube", "posicao", "status",
               "preco_num", "media_num", "variacao_num", "jogos_num"]
    tabela = tabela[colunas]

    print(tabela.sort_values("media_num", ascending=False).head(15).to_string(index=False))

    tabela.to_csv("mercado.csv", index=False, encoding="utf-8-sig")
    print("Salvo em mercado.csv")