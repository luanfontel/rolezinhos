"""Monta um plano a partir da pasta saida/postar-manual (carrossel e stories aprovados à mão)."""
import json, os, shutil
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(AQUI, "saida", "postar-manual")
SEMANA = "2026-12-05-aprovado"
DEST = os.path.join(AQUI, "saida", SEMANA)
os.makedirs(DEST, exist_ok=True)

ordem = ["carrossel-1-capa.jpg", "carrossel-2-pagina1.png", "carrossel-3-pagina2.png",
         "carrossel-4-pagina3.png", "carrossel-5-fim.jpg"]
carrossel = []
for i, f in enumerate(ordem, 1):
    nome = f"carrossel-{i}.jpg"
    Image.open(os.path.join(ORIG, f)).convert("RGB").save(os.path.join(DEST, nome), quality=95)
    carrossel.append(nome)

stories = []
for i in range(1, 7):
    f = [x for x in os.listdir(ORIG) if x.startswith(f"story-{i}-")][0]
    nome = f"story-{i}.mp4"
    shutil.copy(os.path.join(ORIG, f), os.path.join(DEST, nome))
    stories.append(nome)

legenda = open(os.path.join(ORIG, "legenda.txt"), encoding="utf-8").read()
plano = {"semana": SEMANA, "paginas": [], "carrossel": carrossel, "stories": stories,
         "legenda": legenda, "status": "pendente", "aprovado": False, "avisos": []}
json.dump(plano, open(os.path.join(DEST, "plano.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Plano em", DEST, "| carrossel:", len(carrossel), "| stories:", len(stories))
