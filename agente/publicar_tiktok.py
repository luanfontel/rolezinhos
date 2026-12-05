"""Envia os vídeos da semana para o TikTok como RASCUNHO (Content Posting API, video.upload).
Só envia se o plano estiver aprovado. Quem publica de verdade é você, no app do TikTok.

Configuração (agente/.env, nunca commitado):
  TIKTOK_CLIENT_KEY=...      # chave do app (developers.tiktok.com)
  TIKTOK_CLIENT_SECRET=...   # segredo do app
  TIKTOK_ACCESS_TOKEN=...    # gravado por --trocar
  TIKTOK_REFRESH_TOKEN=...   # gravado por --trocar

Uso:
  python agente/publicar_tiktok.py --autorizar                  # mostra o link de autorização
  python agente/publicar_tiktok.py --trocar CODIGO              # troca o código da página de retorno por token
  python agente/publicar_tiktok.py --renovar                    # renova o token (vale 24h; refresh ~1 ano)
  python agente/publicar_tiktok.py --semana 2026-12-05-aprovado --enviar [--so-simular]
"""
import argparse, json, os, sys, urllib.parse, urllib.request, urllib.error

AQUI = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.join(AQUI, ".env")
REDIRECT = "https://rolebelem.com/tiktok-callback.html"
API = "https://open.tiktokapis.com/v2"


def ler_env():
    cfg = {}
    if os.path.exists(ENV):
        for l in open(ENV, encoding="utf-8").read().splitlines():
            if "=" in l and not l.startswith("#"):
                k, v = l.split("=", 1)
                cfg[k] = v
    return cfg


def gravar_env(novos):
    linhas = open(ENV, encoding="utf-8").read().splitlines()
    feitos = set()
    saida = []
    for l in linhas:
        k = l.split("=", 1)[0]
        if k in novos:
            saida.append(f"{k}={novos[k]}")
            feitos.add(k)
        else:
            saida.append(l)
    saida += [f"{k}={v}" for k, v in novos.items() if k not in feitos]
    open(ENV, "w", encoding="utf-8", newline="\n").write("\n".join(saida) + "\n")


def post(url, dados=None, json_body=None, token=None, headers=None, raw=None, metodo="POST"):
    h = dict(headers or {})
    if token:
        h["Authorization"] = "Bearer " + token
    if json_body is not None:
        corpo = json.dumps(json_body).encode()
        h["Content-Type"] = "application/json; charset=UTF-8"
    elif dados is not None:
        corpo = urllib.parse.urlencode(dados).encode()
        h["Content-Type"] = "application/x-www-form-urlencoded"
    else:
        corpo = raw
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, data=corpo, headers=h, method=metodo), timeout=300)
        t = r.read()
        return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        raise SystemExit("Erro do TikTok: " + e.read().decode()[:500])


def tokens(cfg, **extra):
    dados = {"client_key": cfg["TIKTOK_CLIENT_KEY"], "client_secret": cfg["TIKTOK_CLIENT_SECRET"], **extra}
    r = post(f"{API}/oauth/token/", dados=dados)
    if "access_token" not in r:
        raise SystemExit("Erro do TikTok: " + json.dumps(r)[:400])
    gravar_env({"TIKTOK_ACCESS_TOKEN": r["access_token"], "TIKTOK_REFRESH_TOKEN": r.get("refresh_token", "")})
    print("Token gravado no .env (o token de acesso vale ~24h).")


def enviar_rascunho(token, arquivo):
    tam = os.path.getsize(arquivo)
    # um único pedaço (vídeos de até ~64 MB)
    ini = post(f"{API}/post/publish/inbox/video/init/", token=token, json_body={
        "source_info": {"source": "FILE_UPLOAD", "video_size": tam, "chunk_size": tam, "total_chunk_count": 1}})
    if ini.get("error", {}).get("code") != "ok":
        raise SystemExit("Falha ao iniciar o envio: " + json.dumps(ini)[:400])
    url, pid = ini["data"]["upload_url"], ini["data"]["publish_id"]
    post(url, raw=open(arquivo, "rb").read(), metodo="PUT", headers={
        "Content-Type": "video/mp4", "Content-Range": f"bytes 0-{tam - 1}/{tam}"})
    return pid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--autorizar", action="store_true")
    ap.add_argument("--trocar")
    ap.add_argument("--renovar", action="store_true")
    ap.add_argument("--semana")
    ap.add_argument("--enviar", action="store_true")
    ap.add_argument("--so-simular", action="store_true")
    a = ap.parse_args()
    cfg = ler_env()

    if a.autorizar:
        q = urllib.parse.urlencode({"client_key": cfg.get("TIKTOK_CLIENT_KEY", ""), "scope": "user.info.basic,video.upload",
                                    "response_type": "code", "redirect_uri": REDIRECT, "state": "rolebelem"})
        print("Abra no navegador, entre com a conta do TikTok e autorize:\nhttps://www.tiktok.com/v2/auth/authorize/?" + q)
        return
    if a.trocar:
        tokens(cfg, code=urllib.parse.unquote(a.trocar), grant_type="authorization_code", redirect_uri=REDIRECT)
        return
    if a.renovar:
        tokens(cfg, grant_type="refresh_token", refresh_token=cfg["TIKTOK_REFRESH_TOKEN"])
        return
    if a.semana and a.enviar:
        pasta = os.path.join(AQUI, "saida", a.semana)
        pp = os.path.join(pasta, "plano.json")
        plano = json.load(open(pp, encoding="utf-8"))
        if not plano.get("aprovado"):
            raise SystemExit("Plano NÃO aprovado. Rode publicar.py --aprovar primeiro.")
        for f in plano["stories"]:
            arq = os.path.join(pasta, f)
            if a.so_simular:
                print("[simulação] enviaria como rascunho:", arq)
                continue
            print("Rascunho enviado:", f, enviar_rascunho(cfg["TIKTOK_ACCESS_TOKEN"], arq))
        if not a.so_simular:
            plano["tiktok"] = "rascunhos enviados"
            json.dump(plano, open(pp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
