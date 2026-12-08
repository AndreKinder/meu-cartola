import time
import requests
import pandas as pd

BASE = "https://api.cartola.globo.com"
linhas = []

for rodada in range(1, 39):
    pontuados = requests.get(f"{BASE}/atletas/pontuados/{rodada}", timeout=30).json()
    partidas = requests.get(f"{BASE}/partidas/{rodada}", timeout=30).json()

    # Para cada clube: se jogou em casa ou fora, e contra quem
    jogo_do_clube = {}
    for p in partidas.get("partidas", []):
        casa = p["clube_casa_id"]
        fora = p["clube_visitante_id"]
        jogo_do_clube[casa] = ("casa", fora)
        jogo_do_clube[fora] = ("fora", casa)

    atletas = pontuados.get("atletas") or {}
    for atleta_id, a in atletas.items():
        mando, adversario = jogo_do_clube.get(a["clube_id"], (None, None))
        linha = {
            "rodada": rodada,
            "atleta_id": int(atleta_id),
            "apelido": a["apelido"],
            "clube_id": a["clube_id"],
            "posicao_id": a["posicao_id"],
            "pontos": a["pontuacao"],
            "mando": mando,
            "adversario_id": adversario,
        }
        linha.update(a.get("scout") or {})
        linhas.append(linha)

    print(f"Rodada {rodada}: {len(atletas)} jogadores")
    time.sleep(1)  # espera 1 segundo para não sobrecarregar a API

historico = pd.DataFrame(linhas)
scouts = [c for c in historico.columns if c.isupper()]
historico[scouts] = historico[scouts].fillna(0)
historico.to_csv("historico.csv", index=False, encoding="utf-8-sig")
print("Salvo em historico.csv:", len(historico), "linhas")