"""Gera o projeto HyperFrames dos stories (15 s cada) a partir do plano.json."""
import json, os, shutil, sys
from PIL import Image, ImageChops, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DUR = 15


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def gerar(plano_path, proj):
    plano = json.load(open(plano_path, encoding="utf-8"))
    os.makedirs(proj + "/assets/ev", exist_ok=True)
    os.makedirs(proj + "/assets/fonts", exist_ok=True)
    for f in ("InstagramSans-Bold.ttf", "InstagramSans-Medium.ttf"):
        shutil.copy(f"{AQUI}/assets/fonts/{f}", f"{proj}/assets/fonts/{f}")
    for f in ("hyperframes.json", "meta.json", "package.json"):
        origem = f"E:/hyperframes/rolebelem-video/{f}"
        if not os.path.exists(f"{proj}/{f}") and os.path.exists(origem):
            shutil.copy(origem, f"{proj}/{f}")

    base = Image.open(f"{AQUI}/assets/base.webp").convert("RGB")
    band = base.crop((0, 8, 1080, 40))
    bg = Image.new("RGB", (1080, 1920))
    for y in range(0, 1920, 32):
        bg.paste(band, (0, y))
    bg.save(f"{proj}/assets/papel.jpg", quality=92)
    Y0 = 1175
    foot = base.crop((0, Y0, 1080, 1325))

    def limpa(x0, y0, x1, y1):
        for y in range(y0, y1, 32):
            foot.paste(band.crop((x0, 0, x1, min(32, y1 - y))), (x0, y - Y0))
    limpa(945, 1245, 1040, 1285)
    limpa(45, 1238, 435, 1278)
    limpa(458, 1175, 620, 1325)
    foot.save(f"{proj}/assets/rodape.png")
    K = 3
    seal = base.crop((440, 1170, 640, 1330)).resize((200 * K, 160 * K), Image.LANCZOS)
    d = None
    for c in seal.split():
        inv = ImageChops.invert(c)
        d = inv if d is None else ImageChops.lighter(d, inv)
    alpha = d.point(lambda v: max(0, min(255, int((v - 28) * 255 / 45))))
    cx, cy = 100 * K, 80 * K
    disc = Image.new("L", seal.size, 0)
    ImageDraw.Draw(disc).ellipse((cx - 40 * K, cy - 40 * K, cx + 40 * K, cy + 40 * K), fill=255)
    outer = Image.new("L", seal.size, 0)
    ImageDraw.Draw(outer).ellipse((cx - 69 * K, cy - 69 * K, cx + 69 * K, cy + 69 * K), fill=255)
    ring = Image.new("RGBA", seal.size, (0, 0, 0, 0))
    ring.putalpha(ImageChops.multiply(ImageChops.subtract(alpha, disc), outer))
    ring.save(f"{proj}/assets/anel.png")
    sun = seal.convert("RGBA")
    sun.putalpha(ImageChops.multiply(alpha, disc))
    sun.save(f"{proj}/assets/sol.png")

    stories = []
    for pg in plano["paginas"]:
        itens = pg["itens"]
        for h in range(0, len(itens), 5):
            parte = itens[h:h + 5]
            if len(parte) == 5:
                stories.append((pg["dia"], pg["data"], pg["cat"], parte))
    N = len(stories)
    html = []
    for si, (dia, data, cat, evs) in enumerate(stories):
        S = si * DUR
        cards = []
        for ci, ev in enumerate(evs):
            n = f"s{si}c{ci}"
            shutil.copy(f'{RAIZ}/{ev["foto"]}', f"{proj}/assets/ev/{n}.jpg")
            cards.append(f'<div class="card" id="{n}"><div class="ph"><img id="{n}i" src="assets/ev/{n}.jpg" alt=""></div><div class="tx"><div class="t">{esc(ev["t"])}</div><div class="m">{esc(ev["hora"])} · {esc(ev["lugar"])}</div><div class="p">{esc(ev["preco"])}</div></div></div>')
        html.append(f'''
<section class="clip story" id="st{si}" data-start="{S}" data-duration="{DUR}" data-track-index="1">
  <div class="hd">
    <div class="word" id="w{si}"><svg class="ws" width="415" height="112" viewBox="0 0 415 112"><text x="0" y="100" textLength="415" lengthAdjust="spacingAndGlyphs" font-family="Instagram Sans" font-weight="700" font-size="98" fill="#000" stroke="#000" stroke-width="5" stroke-linejoin="round">{dia}</text></svg></div>
    <div class="pill" id="pl{si}">{data}</div>
    <div class="cat" id="ct{si}">{cat[0]}<br>{cat[1]}</div>
  </div>
  <div class="list">{''.join(cards)}</div>
  <img class="foot" id="ft{si}" src="assets/rodape.png" alt="">
  <svg class="mk" id="mk{si}" width="357" height="40" viewBox="0 0 357 40"><text x="0" y="31" textLength="357" lengthAdjust="spacingAndGlyphs" font-family="Instagram Sans" font-weight="700" font-size="36" fill="#000" stroke="#000" stroke-width="1.6" stroke-linejoin="round">rolebelem.com</text></svg>
  <div class="seal" id="se{si}"><img class="anel" id="an{si}" src="assets/anel.png" alt=""><img class="sol" src="assets/sol.png" alt=""></div>
  <div class="cnt" id="cn{si}">{si + 1:02d}/{N:02d}</div>
</section>''')

    page = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family:"Instagram Sans"; src:url("assets/fonts/InstagramSans-Medium.ttf") format("truetype"); font-weight:500; }}
@font-face {{ font-family:"Instagram Sans"; src:url("assets/fonts/InstagramSans-Bold.ttf") format("truetype"); font-weight:700; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:1080px; height:1920px; overflow:hidden; background:#fffcfe; font-family:"Instagram Sans",sans-serif; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:url("assets/papel.jpg"); }}
.story {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
.hd {{ position:absolute; left:0; top:210px; width:1080px; height:110px; }}
.word {{ position:absolute; left:55px; top:-24px; width:415px; height:112px; overflow:hidden; }}
.ws {{ display:block; }}
.pill {{ position:absolute; left:495px; top:14px; width:256px; height:40px; background:#030507; color:#fff; font-weight:700; font-size:28px; line-height:40px; text-align:center; transform-origin:left center; }}
.cat {{ position:absolute; left:778px; top:-4px; font-weight:700; font-size:30px; line-height:28px; color:#153a87; padding-top:10px; }}
.list {{ position:absolute; left:60px; top:400px; width:960px; }}
.card {{ position:relative; width:960px; height:215px; margin-bottom:22px; border-radius:38px; background:#153a87; overflow:hidden; }}
.ph {{ position:absolute; left:14px; top:14px; width:170px; height:187px; border-radius:28px; overflow:hidden; }}
.ph img {{ width:170px; height:187px; object-fit:cover; object-position:50% 25%; display:block; }}
.tx {{ position:absolute; left:210px; right:28px; top:0; height:215px; display:flex; flex-direction:column; justify-content:center; }}
.t {{ color:#fff; font-weight:700; font-size:45px; line-height:1.1; }}
.m {{ color:#bed6ff; font-weight:500; font-size:29px; line-height:1.2; margin-top:10px; }}
.p {{ color:#ffcd3c; font-weight:700; font-size:31px; margin-top:8px; }}
.foot {{ position:absolute; left:0; top:1597px; width:1080px; height:150px; }}
.mk {{ position:absolute; left:56px; top:1662px; }}
.seal {{ position:absolute; left:440px; top:1592px; width:200px; height:160px; }}
.seal img {{ position:absolute; left:0; top:0; width:200px; height:160px; }}
.cnt {{ position:absolute; left:940px; width:100px; text-align:center; top:1672px; line-height:30px; font-weight:500; font-size:26px; color:#000; }}
</style></head><body>
<div id="root" data-composition-id="stories" data-start="0" data-duration="{DUR * N}" data-width="1080" data-height="1920">
{''.join(html)}
</div>
<script>
const tl = gsap.timeline({{ paused:true }});
for (let s = 0; s < {N}; s++) {{
  const S = s * {DUR};
  tl.from("#w"+s+" svg", {{ yPercent:110, duration:.7, ease:"power4.out" }}, S+.05);
  tl.from("#pl"+s, {{ scaleX:0, duration:.5, ease:"power3.out" }}, S+.3);
  tl.from("#ct"+s, {{ opacity:0, y:14, filter:"blur(10px)", duration:.6, ease:"power2.out" }}, S+.4);
  tl.from("#ft"+s+", #cn"+s+", #mk"+s+", #se"+s, {{ opacity:0, duration:.5 }}, S+.2);
  tl.fromTo("#an"+s, {{ rotation:S*8 }}, {{ rotation:(S+{DUR})*8, duration:{DUR}, ease:"none", transformOrigin:"50% 50%" }}, S);
  for (let c = 0; c < 5; c++) {{
    const id = "#s"+s+"c"+c, at = S + .7 + c*.6;
    tl.from(id, {{ y:90, opacity:0, scale:.94, duration:.6, ease:"back.out(1.4)" }}, at);
    tl.from(id+"i", {{ scale:1.25, duration:12, ease:"power1.out" }}, at);
    tl.from(id+" .t", {{ x:-24, opacity:0, duration:.5, ease:"power3.out" }}, at+.18);
    tl.from(id+" .m", {{ opacity:0, duration:.4 }}, at+.35);
    tl.from(id+" .p", {{ opacity:0, scale:.6, transformOrigin:"0 50%", duration:.5, ease:"back.out(2.2)" }}, at+.6);
    tl.to(id+" .p", {{ scale:1.1, transformOrigin:"0 50%", duration:.35, yoyo:true, repeat:1, ease:"sine.inOut" }}, at+4+c*.5);
    tl.to(id, {{ x:-140, opacity:0, duration:.4, ease:"power2.in" }}, S+14.1+c*.07);
  }}
  tl.to("#w"+s+", #pl"+s+", #ct"+s+", #ft"+s+", #cn"+s+", #mk"+s+", #se"+s, {{ opacity:0, duration:.3 }}, S+14.55);
}}
window.__timelines = window.__timelines || {{}}; window.__timelines["stories"] = tl;
</script></body></html>'''
    open(proj + "/index.html", "w", encoding="utf-8").write(page)
    return N


if __name__ == "__main__":
    print(gerar(sys.argv[1], sys.argv[2]))
