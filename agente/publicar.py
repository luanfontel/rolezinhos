"""Publica no Instagram pela API oficial (Graph API, Content Publishing).
Só publica se o plano estiver APROVADO. Não curte, não segue, não manda mensagem.

Configuração (agente/.env, nunca commitado):
  IG_USER_ID=...          # ID da conta profissional do Instagram
  IG_ACCESS_TOKEN=...     # token de longa duração (permissão instagram_content_publish)
  BASE_URL=https://rolebelem.com/posts    # onde as mídias ficam públicas

Uso:
  python agente/publicar.py --semana 2026-12-05 --aprovar     # registra sua aprovação
  python agente/publicar.py --semana 2026-12-05 --publicar    # hospeda as mídias e publica
  python agente/publicar.py --semana 2026-12-05 --publicar --so-simular   # mostra o que faria
"""
import argparse, json, os, shutil, subprocess, sys, time, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
API = "https://graph.facebook.com/v21.0"


def env():
    cfg = {}
    p = os.path.join(AQUI, ".env")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if "=" in l and not l.strip().startswith("#"):
                k, v = l.strip().split("=", 1)
                cfg[k] = v
    return cfg


def chamar(metodo, caminho, token, **p):
    p["access_token"] = token
    dados = urllib.parse.urlencode(p).encode()
    url = f"{API}/{caminho}"
    if metodo == "GET":
        r = urllib.request.urlopen(url + "?" + dados.decode(), timeout=60)
    else:
        r = urllib.request.urlopen(urllib.request.Request(url, data=dados), timeout=120)
    return json.loads(r.read())


def esperar(id_, token):
    for _ in range(60):
        s = chamar("GET", id_, token, fields="status_code,status")
        if s.get("status_code") == "FINISHED":
            return
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Falha no processamento de {id_}: {s}")
        time.sleep(5)
    raise SystemExit(f"Tempo esgotado esperando {id_}")


def hospedar(pasta, semana, base_url, simular):
    """Copia as mídias para posts/<semana>/ no site e publica via git (GitHub Pages)."""
    destino = os.path.join(RAIZ, "posts", semana)
    if simular:
        print("[simulação] copiaria mídias para", destino, "e faria git push")
        return
    os.makedirs(destino, exist_ok=True)
    for f in os.listdir(pasta):
        if f.endswith((".jpg", ".mp4")):
            shutil.copy(os.path.join(pasta, f), destino)
    git = ["git", "-c", "user.name=luanfontel", "-c", "user.email=123702521+luanfontel@users.noreply.github.com"]
    subprocess.run(git + ["add", "posts"], cwd=RAIZ, check=True)
    subprocess.run(git + ["commit", "-m", f"Mídias da semana {semana} para o Instagram"], cwd=RAIZ, check=True)
    subprocess.run(["git", "push", "origin", "main"], cwd=RAIZ, check=True)
    arquivo = [f for f in os.listdir(destino) if f.endswith(".jpg")][0]
    url = f"{base_url}/{semana}/{arquivo}"
    for _ in range(40):  # GitHub Pages leva ~1 min
        try:
            if urllib.request.urlopen(url, timeout=20).status == 200:
                return
        except Exception:
            pass
        time.sleep(10)
    raise SystemExit("A mídia não ficou pública a tempo: " + url)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--semana", required=True)
    ap.add_argument("--aprovar", action="store_true")
    ap.add_argument("--publicar", action="store_true")
    ap.add_argument("--so-simular", action="store_true")
    a = ap.parse_args()
    pasta = os.path.join(AQUI, "saida", a.semana)
    pp = os.path.join(pasta, "plano.json")
    plano = json.load(open(pp, encoding="utf-8"))

    if a.aprovar:
        plano["aprovado"] = True
        plano["aprovado_em"] = time.strftime("%Y-%m-%d %H:%M")
        json.dump(plano, open(pp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Aprovado. Agora: --publicar")
        return
    if not a.publicar:
        print(json.dumps({k: plano[k] for k in ("semana", "status", "aprovado", "carrossel", "stories")}, ensure_ascii=False, indent=1))
        return
    if not plano.get("aprovado") and not a.so_simular:
        raise SystemExit("Plano NÃO aprovado. Revise os arquivos e rode com --aprovar primeiro.")
    if plano["status"] == "publicado":
        raise SystemExit("Esta semana já foi publicada.")

    cfg = env()
    sim = a.so_simular
    if not sim and not (cfg.get("IG_USER_ID") and cfg.get("IG_ACCESS_TOKEN") and cfg.get("BASE_URL")):
        raise SystemExit("Preencha agente/.env (veja .env.example).")
    base_url = cfg.get("BASE_URL", "https://rolebelem.com/posts").rstrip("/")
    hospedar(pasta, a.semana, base_url, sim)
    ig, tok = cfg.get("IG_USER_ID"), cfg.get("IG_ACCESS_TOKEN")

    # carrossel
    filhos = []
    for f in plano["carrossel"]:
        url = f"{base_url}/{a.semana}/{f}"
        if sim:
            print("[simulação] item do carrossel:", url)
            continue
        filhos.append(chamar("POST", f"{ig}/media", tok, image_url=url, is_carousel_item="true")["id"])
    if not sim:
        cont = chamar("POST", f"{ig}/media", tok, media_type="CAROUSEL", children=",".join(filhos),
                      caption=plano["legenda"])["id"]
        esperar(cont, tok)
        print("Carrossel publicado:", chamar("POST", f"{ig}/media_publish", tok, creation_id=cont)["id"])
    else:
        print("[simulação] publicaria o carrossel com a legenda:\n", plano["legenda"])

    # stories (um por vez, em ordem)
    for f in plano["stories"]:
        url = f"{base_url}/{a.semana}/{f}"
        if sim:
            print("[simulação] story:", url)
            continue
        cont = chamar("POST", f"{ig}/media", tok, media_type="STORIES", video_url=url)["id"]
        esperar(cont, tok)
        print("Story publicado:", f, chamar("POST", f"{ig}/media_publish", tok, creation_id=cont)["id"])
        time.sleep(3)

    if not sim:
        plano["status"] = "publicado"
        json.dump(plano, open(pp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
