"""Troca o token de curta duração do .env por um de longa duração (~60 dias).
Precisa de APP_ID e APP_SECRET no agente/.env. Não imprime nenhum segredo."""
import json, os, urllib.parse, urllib.request, urllib.error

AQUI = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(AQUI, ".env")
linhas = open(p, encoding="utf-8").read().splitlines()
cfg = {l.split("=", 1)[0]: l.split("=", 1)[1] for l in linhas if "=" in l and not l.startswith("#")}
for k in ("APP_ID", "APP_SECRET", "IG_ACCESS_TOKEN"):
    if not cfg.get(k):
        raise SystemExit(f"Falta {k} no agente/.env")
q = urllib.parse.urlencode({"grant_type": "fb_exchange_token", "client_id": cfg["APP_ID"],
                            "client_secret": cfg["APP_SECRET"], "fb_exchange_token": cfg["IG_ACCESS_TOKEN"]})
try:
    r = json.loads(urllib.request.urlopen("https://graph.facebook.com/v21.0/oauth/access_token?" + q, timeout=60).read())
except urllib.error.HTTPError as e:
    raise SystemExit("Erro da Meta: " + e.read().decode()[:300])
novo = r["access_token"]
saida = [("IG_ACCESS_TOKEN=" + novo) if l.startswith("IG_ACCESS_TOKEN=") else l for l in linhas]
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(saida) + "\n")
dias = round(r.get("expires_in", 0) / 86400)
print(f"Token de longa duração gravado no .env (validade ~{dias} dias).")
