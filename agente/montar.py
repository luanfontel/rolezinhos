"""Monta o conteúdo do fim de semana: escolhe eventos, gera carrossel (JPG),
stories (MP4, opcional) e a legenda. NÃO publica nada: deixa tudo em
agente/saida/<sábado>/ com plano.json em status "pendente" para aprovação.

Uso:
  python agente/montar.py                      # próximo fim de semana
  python agente/montar.py --sabado 2026-12-12  # fim de semana específico
  python agente/montar.py --stories            # também renderiza os stories (HyperFrames)
"""
import argparse, datetime, json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import arte

CENTRO = {"Campina", "Cidade Velha", "Reduto", "Nazaré", "Batista Campos", "Umarizal", "Jurunas", "São Brás", "Marco"}
DIAS = {5: "SÁBADO", 6: "DOMINGO"}
MESES = ["", "JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO", "JULHO", "AGOSTO", "SETEMBRO",
         "OUTUBRO", "NOVEMBRO", "DEZEMBRO"]
PESO = {"festival": 4, "cultura": 3, "gastro": 3, "geek": 3, "oficina": 2, "musica": 3, "manha": 1}


def proximo_sabado(hoje):
    wd = hoje.weekday()  # seg=0 ... sáb=5, dom=6
    if wd == 6:
        return hoje - datetime.timedelta(days=1)
    return hoje + datetime.timedelta(days=(5 - wd))


def hora_num(h):
    m = re.match(r"(\d{1,2})h(\d{2})?", h or "")
    return int(m.group(1)) * 60 + int(m.group(2) or 0) if m else 9999


def curto_preco(p):
    if not p:
        return "Confira"
    p = re.split(r"\s*[(;]", p)[0].strip()
    return p if len(p) <= 26 else "Confira o valor"


def candidatos(eventos, dia):
    saida = []
    for e in eventos:
        if e["data"] != dia or e.get("bairro") not in CENTRO or "rodizio" in e["id"]:
            continue
        foto = e.get("img") or ""
        if not foto.startswith("ev/") or not os.path.exists(os.path.join(RAIZ, foto)):
            continue
        score = PESO.get(e.get("cat"), 1) + (0 if os.path.basename(foto).startswith("logo") else 2)
        saida.append({
            "id": e["id"], "cat": e.get("cat"), "score": score, "foto": foto,
            "t": e["t"], "hora": e.get("hora") or "Confira",
            "lugar": f'{e["lugar"].split(" (")[0]}, {e["bairro"]}' if len(e["lugar"]) < 26 else e["lugar"].split(" (")[0],
            "preco": curto_preco(e.get("preco")), "fonte": e.get("fonte"),
        })
    saida.sort(key=lambda x: (-x["score"], hora_num(x["hora"])))
    return saida


def pagina(dia, data, cat, itens):
    itens = sorted(itens, key=lambda x: hora_num(x["hora"]))
    return {"dia": dia, "data": data, "cat": cat, "itens": itens}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sabado")
    ap.add_argument("--stories", action="store_true")
    a = ap.parse_args()
    sab = datetime.date.fromisoformat(a.sabado) if a.sabado else proximo_sabado(datetime.date.today())
    dom = sab + datetime.timedelta(days=1)
    agenda = json.load(open(os.path.join(RAIZ, "agenda.json"), encoding="utf-8"))["eventos"]

    cs = candidatos(agenda, sab.isoformat())
    cd = candidatos(agenda, dom.isoformat())
    musica = [x for x in cs if x["cat"] == "musica"][:10]
    usados = {x["id"] for x in musica}
    resto = [x for x in cs if x["id"] not in usados]
    feiras = resto[:10]
    domingo = cd[:10]

    def rot(d):
        return f"{d.day} DE {MESES[d.month]}"
    paginas, avisos = [], []
    for nome, itens, dia, d, cat in (
        ("sábado festas", musica, "SÁBADO", sab, ["FESTAS", "E MÚSICA"]),
        ("sábado feiras", feiras, "SÁBADO", sab, ["FEIRAS", "E CULTURA"]),
        ("domingo", domingo, "DOMINGO", dom, ["FEIRAS", "E FESTAS"]),
    ):
        if len(itens) == 10:
            paginas.append(pagina(dia, rot(d), cat, itens))
        else:
            avisos.append(f"Página '{nome}' descartada: só {len(itens)} eventos elegíveis (precisa de 10).")
    if not paginas:
        print("Nada a montar.", *avisos, sep="\n")
        sys.exit(1)

    pasta = os.path.join(AQUI, "saida", sab.isoformat())
    os.makedirs(pasta, exist_ok=True)
    if sab.month == dom.month:
        texto_data = f"{sab.day} E {dom.day} DE {MESES[sab.month]}"
    else:
        texto_data = f"{sab.day} DE {MESES[sab.month][:3]} E {dom.day} DE {MESES[dom.month][:3]}"
    arquivos = ["carrossel-1.jpg"]
    arte.capa(os.path.join(pasta, arquivos[0]), texto_data)
    for i, pg in enumerate(paginas, 1):
        nome = f"carrossel-{i + 1}.jpg"
        arte.pagina(os.path.join(pasta, nome), pg, i, len(paginas))
        arquivos.append(nome)
    arquivos.append(f"carrossel-{len(paginas) + 2}.jpg")
    arte.fim(os.path.join(pasta, arquivos[-1]), texto_data)

    legenda = (f"O que rola em Belém neste fim de semana ({sab.day} e {dom.day}/{dom.month:02d}) 🎉\n"
               f"Arrasta pro lado ➡️ e escolhe o seu rolê. Salva e manda pra galera!\n\n"
               f"Todos os eventos, mapa e filtros em rolebelem.com\n\n"
               f"#belem #para #rolebelem #agendabelem #fimdesemana")
    plano = {"semana": sab.isoformat(), "paginas": paginas, "carrossel": arquivos, "stories": [],
             "legenda": legenda, "status": "pendente", "aprovado": False, "avisos": avisos}
    plano_path = os.path.join(pasta, "plano.json")
    json.dump(plano, open(plano_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    if a.stories:
        proj = "E:/hyperframes/rolezinhos-stories"
        import stories_gen
        n = stories_gen.gerar(plano_path, proj)
        env = dict(os.environ)
        env["PATH"] = "E:\\tools\\node;E:\\tools\\ffmpeg\\bin;" + env["PATH"]
        env["TEMP"] = env["TMP"] = "E:\\claude-temp"
        cli = r"C:\Users\Usuario\.claude\skills\hyperframes\scripts\plugin-cli.mjs"
        tudo = f"renders/semana-{sab.isoformat()}.mp4"
        subprocess.run(["node", cli, "render", "--output", tudo], cwd=proj, env=env, check=True)
        for i in range(n):
            nome = f"story-{i + 1}.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(i * 15), "-t", "15", "-i",
                            os.path.join(proj, tudo), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-an", os.path.join(pasta, nome)], env=env, check=True)
            plano["stories"].append(nome)
        json.dump(plano, open(plano_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"Pronto em {pasta}")
    print("Carrossel:", ", ".join(arquivos), "| Stories:", len(plano["stories"]))
    for v in avisos:
        print("AVISO:", v)
    print("Revise os arquivos e aprove com: python agente/publicar.py --semana", sab.isoformat(), "--aprovar")


if __name__ == "__main__":
    main()
