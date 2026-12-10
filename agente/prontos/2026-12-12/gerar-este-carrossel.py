import json, os, re, sys
RAIZ = sys.argv[1]; OUT = sys.argv[2]
sys.path.insert(0, os.path.join(RAIZ, "agente"))
import arte, montar
from PIL import ImageDraw
A = {e["id"]: e for e in json.load(open(os.path.join(RAIZ, "agenda.json"), encoding="utf-8"))["eventos"]}
DIA = {"2026-12-11": "Sex", "2026-12-12": "Sáb", "2026-12-13": "Dom"}
def preco(p):
    v = re.findall(r"R\$\s*\d+(?:,\d+)?", p or "")
    if len(v) >= 2 and "lote" not in (p or "").lower():
        a, b = v[0].replace("R$ ", "R$ ").strip(), v[-1].strip()
        return f"{a} a {b}"
    if v and "lote" in (p or "").lower():
        return f"1º lote: {v[0]}"
    return montar.curto_preco(p)
def ev(i):
    e = A[i]
    lugar = e["lugar"].split(" (")[0]
    b = e.get("bairro")
    if b and b != lugar and len(lugar) < 26:
        lugar = f"{lugar}, {b}"
    h = e.get("hora") or "Confira"
    return {"id": i, "foto": e["img"], "t": e["t"].split(" (")[0], "dia": e["data"],
            "hora": f'{DIA[e["data"]]} · {h}', "lugar": lugar, "preco": preco(e.get("preco"))}
ord_ = lambda x: (x["dia"], montar.hora_num(x["hora"].split(" · ")[1]))
P = [
 ("SEX E SÁB", "11 E 12 DE DEZ", ["MÚSICA", "E CULTURA"],
  "psica-2026-20261211 bb-erauma-vez-20261211 bb-zonafranca-20261211 bb-baile-cupijo-20261211 geekzada-262-20261212 hitlegends-academy-20261212 alinefolha-bolasnatal-20261212 bb-nossotom-20261212 mundo-psicodelico-20261212 bilao-prereveillon-20261212"),
 ("SÁB E DOM", "12 E 13 DE DEZ", ["FESTAS", "E TEATRO"],
  "seen-sunset-20261212 bb-zonafranca-20261212 studiopub-anos80-20261212 geekzada-262-20261213 bb-batucada-beco-20261213 junhao-prereveillon-20261213 bb-hilda-20261213 bb-zonafranca-20261213"),
]
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.startswith("carrossel-"): os.remove(os.path.join(OUT, f))
texto = "11 A 13 DE DEZEMBRO"
arte.capa(os.path.join(OUT, "carrossel-1.jpg"), texto)
for n, (dia, data, cat, ids) in enumerate(P, 1):
    itens = sorted([ev(i) for i in ids.split()], key=ord_)
    img = arte.base.copy()
    arte.header(img, dia, data, cat, f"{n:02d}/{len(P):02d}")
    arte.marca(img)
    d = ImageDraw.Draw(img)
    bx = arte.boxes()
    for b, e in zip(bx, itens):
        arte.card(img, d, b, e)
    for b in bx[len(itens):]:
        arte.paper(img, (b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6))
    img.convert("RGB").save(os.path.join(OUT, f"carrossel-{n + 1}.jpg"), quality=95)
    print(dia, [(e["hora"], e["t"][:25], e["preco"]) for e in itens])
arte.fim(os.path.join(OUT, f"carrossel-{len(P) + 2}.jpg"), texto)
