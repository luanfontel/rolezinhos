"""Gera os 5 vídeos de TikTok (1080x1920) do Rolê Belém em um projeto HyperFrames e os renderiza.
Só usa eventos reais de agenda.json (pelo id). Uso: python agente/tiktok_gen.py [--so-gerar]
Saída: agente/saida/tiktok/<pasta>/video-N-*.mp4 (nunca publica nada)."""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PROJ = "E:/hyperframes/rolezinhos-tiktok"
SAIDA = os.path.join(AQUI, "saida", "tiktok", "2026-12-05")
STORIES = "E:/hyperframes/rolezinhos-stories/assets"

AG = json.load(open(RAIZ + "/agenda.json", encoding="utf-8"))
AG = AG if isinstance(AG, list) else AG.get("eventos", AG)
FOTO = {e["id"]: e["img"] for e in AG if e.get("img")}

# it = (id do evento, título curto, [linhas de apoio], selo)
V = [
    dict(nome="video-1-3-roles-de-graca", hook=("3 ROLÊS", "DE GRAÇA"), sub="nesse fim de semana em Belém", d=3.2,
         cta="Salva e manda pra galera", itens=[
        ("feira-amazonia-natal-20261205", "Feira Amazônia de Natal", [("m", "Sáb · 10h · Jurunas"), ("p", "Grátis")], "1"),
        ("bb-circular-20261206", "Circular Campina Cidade Velha", [("m", "Dom · 8h30 · Praça do Carmo"), ("p", "Grátis")], "2"),
        ("bb-batucada-beco-20261206", "Batucada Beco do Carmo", [("m", "Dom · 16h · Cidade Velha"), ("p", "Grátis")], "3")]),
    dict(nome="video-2-roteiro-do-sabado", hook=("SÁBADO", "EM BELÉM"), sub="roteiro do dia: manhã, tarde e noite", d=3.4,
         cta="Qual vai ser o seu roteiro?", itens=[
        ("feira-amazonia-natal-20261205", "Feira Amazônia de Natal", [("m", "Manhã · Polo Joalheiro, Jurunas"), ("p", "Grátis")], "10h"),
        ("seen-sunset-20261205", "Sunset SEEN", [("m", "Fim de tarde · SEEN Belém, Campina"), ("p", "Confira o valor")], "17h"),
        ("galpao500-sabado-20261205", "Sábado no Galpão 500", [("m", "Noite · Galpão 500, Campina"), ("p", "Entrada free até 23h")], "20h")]),
    dict(nome="video-3-marque-quem-levaria", hook=("MARCA QUEM", "VAI NO PAGODE"), sub="contigo neste fim de semana", d=3.2,
         cta="Marca aí nos comentários", itens=[
        ("ovibe-pagode-20261205", "Pagode é Delas", [("m", "Sáb · Ôvibe, Nazaré"), ("p", "Grátis até 22h")], "SÁB"),
        ("galpao500-sabado-20261205", "Sábado no Galpão 500", [("m", "Sáb · 20h · Galpão 500, Campina"), ("p", "Entrada free até 23h")], "SÁB"),
        ("mangajambu-pagode-20261206", "Pagode do Manga", [("m", "Dom · Manga Jambu · final da Copa"), ("p", "Ingressos no Sympla")], "DOM")]),
    dict(nome="video-4-evento-em-destaque", hook=("VALE O", "ROLÊ?"), sub="evento em destaque", d=6.5,
         cta="Marca quem iria com você", itens=[
        ("nabera-sunsetmaneva-20261206", "Sunset do Maneva", [("m", "com convidados · NaBêra Bar"), ("m", "Domingo · 16h · Cidade Velha"), ("p", "Ingressos na Tickzi · 3º lote em venda")], "DOM"),
        ]),
    dict(nome="video-5-serie-roles-do-fim-de-semana", hook=("ROLÊS DO", "FIM DE SEMANA"), sub="5 e 6 de dezembro · Belém", d=1.75,
         cta="Toda semana tem um novo", itens=[
        ("seen-sunset-20261205", "Sunset SEEN", [("m", "Sáb · 17h · Campina")], "SÁB"),
        ("galpao500-sabado-20261205", "Sábado no Galpão 500", [("m", "Sáb · 20h · Campina")], "SÁB"),
        ("cinemaqueer-caixa-20261205", "Cinema Queer na CAIXA", [("m", "Sáb · 10h15 · Reduto · grátis")], "SÁB"),
        ("feira-amazonia-natal-20261205", "Feira Amazônia de Natal", [("m", "Sáb · 10h · Jurunas · grátis")], "SÁB"),
        ("bb-circular-20261206", "Circular Campina Cidade Velha", [("m", "Dom · 8h30 · Cidade Velha · grátis")], "DOM"),
        ("nabera-sunsetmaneva-20261206", "Sunset do Maneva", [("m", "Dom · 16h · NaBêra, Cidade Velha")], "DOM"),
        ("feira-nipo-natal-20261206", "Feira da Nipo", [("m", "Dom · 9h · São Brás · grátis")], "DOM"),
        ("pokebelempa-trocas-20261206", "Troca de cartas Pokémon", [("m", "Dom · 9h · Praça da República · grátis")], "DOM")]),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def prep(eid, tag):
    """Fundo desfocado + flyer com cantos arredondados (PNG)."""
    src = Image.open(f"{RAIZ}/{FOTO[eid]}").convert("RGB")
    bg = src.copy()
    s = max(1080 / bg.width, 1920 / bg.height)
    bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1), Image.LANCZOS)
    x, y = (bg.width - 1080) // 2, (bg.height - 1920) // 2
    bg = bg.crop((x, y, x + 1080, y + 1920)).filter(ImageFilter.GaussianBlur(38))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg.save(f"{PROJ}/assets/ev/{tag}_bg.jpg", quality=88)
    fl = src
    fl.save(f"{PROJ}/assets/ev/{tag}_raw.jpg", quality=92)
    return src.size


def montar_flyer(tag, w, h, box_w, box_h):
    """Redimensiona o flyer para caber na caixa e arredonda os cantos."""
    im = Image.open(f"{PROJ}/assets/ev/{tag}_raw.jpg")
    s = min(box_w / im.width, box_h / im.height)
    nw, nh = int(im.width * s), int(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    b = 10
    out = Image.new("RGBA", (nw + 2 * b, nh + 2 * b), (0, 0, 0, 0))
    m = Image.new("L", out.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, out.width - 1, out.height - 1), 36, fill=255)
    out.paste((255, 255, 255, 255), (0, 0), m)
    m2 = Image.new("L", (nw, nh), 0)
    ImageDraw.Draw(m2).rounded_rectangle((0, 0, nw - 1, nh - 1), 28, fill=255)
    out.paste(im.convert("RGBA"), (b, b), m2)
    out.save(f"{PROJ}/assets/ev/{tag}.png")
    return out.size


def gerar():
    os.makedirs(PROJ + "/assets/ev", exist_ok=True)
    os.makedirs(PROJ + "/assets/fonts", exist_ok=True)
    for f in ("InstagramSans-Bold.ttf", "InstagramSans-Medium.ttf"):
        shutil.copy(f"{AQUI}/assets/fonts/{f}", f"{PROJ}/assets/fonts/{f}")
    for f in ("papel.jpg", "sol.png", "anel.png"):
        shutil.copy(f"{STORIES}/{f}", f"{PROJ}/assets/{f}")
    for f in ("hyperframes.json", "meta.json", "package.json"):
        o = f"E:/hyperframes/rolebelem-video/{f}"
        if not os.path.exists(f"{PROJ}/{f}") and os.path.exists(o):
            shutil.copy(o, f"{PROJ}/{f}")

    html, js, cortes = [], [], []
    t0 = 0.0
    for vi, v in enumerate(V):
        ini_video = t0
        itens = v["itens"]
        # ---- gancho
        hd = 3.0
        tags = []
        for ii, it in enumerate(itens[:3]):
            tag = f"v{vi}i{ii}"
            tags.append(tag)
        for ii, it in enumerate(itens):
            tag = f"v{vi}i{ii}"
            prep(it[0], tag)
        # leque de flyers no gancho (até 3)
        n = len(tags)
        pos = {1: [(340, 1010, 0)], 2: [(100, 1020, -6), (580, 1020, 6)], 3: [(40, 1040, -7), (340, 1010, 0), (640, 1040, 7)]}[n]
        # o primeiro flyer fica sempre em destaque no meio: reordena para o 1º ir no centro quando n==3
        ordem = list(range(n))
        if n == 3:
            ordem = [0, 2, 1]
        imgs = []
        for k, (x, y, r) in enumerate(pos):
            tag = tags[ordem[k]]
            imgs.append(f'<img class="lq" id="{tag}q" src="assets/ev/{tag}h.png" alt="" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">')
        S = t0
        l1, l2 = v["hook"]
        html.append(f'''
<section class="clip sc hook" id="h{vi}" data-start="{S:.2f}" data-duration="{hd:.2f}" data-track-index="1">
  <div class="pilb" id="h{vi}p">ROLÊ BELÉM</div>
  <div class="hl" id="h{vi}a">{esc(l1)}</div>
  <div class="hl h2" id="h{vi}b"><span>{esc(l2)}</span></div>
  <div class="sub" id="h{vi}s">{esc(v["sub"])}</div>
  {''.join(imgs)}
</section>''')
        js.append(f'''

tl.from("#h{vi}a", {{scale:1.18, duration:.45, ease:"back.out(1.6)", transformOrigin:"50% 50%"}}, {S:.2f});
tl.from("#h{vi}b", {{scale:1.18, duration:.45, ease:"back.out(1.6)", transformOrigin:"50% 50%"}}, {S+.15:.2f});
tl.from("#h{vi}s", {{opacity:0, y:30, duration:.5, ease:"power3.out"}}, {S+.45:.2f});''')
        for k, tag in enumerate(tags):
            js.append(f'tl.from("#{tag}q", {{y:200, scale:.85, duration:.55, ease:"back.out(1.5)"}}, {S+.3+k*.15:.2f});')
        t0 += hd

        # ---- itens
        for ii, (eid, titulo, linhas, selo) in enumerate(itens):
            tag = f"v{vi}i{ii}"
            d = v["d"]
            nl = len(linhas)
            card_h = 40 + 66 + sum(52 if c == "m" else 58 for c, _ in linhas) + 14
            card_top = 1250 - card_h
            fb_h = card_top - 30 - 270
            fw, fh = montar_flyer(tag, 0, 0, 900, fb_h)
            fx, fy = (1080 - fw) // 2, 270 + (fb_h - fh) // 2
            S = t0
            ls = "".join(f'<div class="{c}" id="{tag}l{k}">{esc(tx)}</div>' for k, (c, tx) in enumerate(linhas))
            flash = v["d"] < 2
            if flash:
                cls = "badge dia"
                bw = 170
            else:
                cls = "badge"
                bw = 160 if len(selo) < 4 else 190
            html.append(f'''
<section class="clip sc" id="{tag}s" data-start="{S:.2f}" data-duration="{d:.2f}" data-track-index="1">
  <img class="bgi" data-layout-allow-overflow id="{tag}b" src="assets/ev/{tag}_bg.jpg" alt="">
  <img class="fly" id="{tag}f" src="assets/ev/{tag}.png" alt="" style="left:{fx}px;top:{fy}px;width:{fw}px;height:{fh}px">
  <div class="{cls}" id="{tag}g" style="left:{max(112, fx)}px;top:{max(250, fy - 24)}px;min-width:{bw}px">{esc(selo)}</div>
  <div class="card" id="{tag}c" style="top:{card_top}px;height:{card_h}px"><div class="t" id="{tag}t">{esc(titulo)}</div>{ls}</div>
</section>''')
            st = min(.9, (d - 1.4) / max(1, nl + 1)) if not flash else .12
            js.append(f'''
tl.fromTo("#{tag}b", {{scale:1.0}}, {{scale:1.12, duration:{d:.2f}, ease:"none"}}, {S:.2f});
tl.from("#{tag}f", {{y:80, scale:.86, opacity:0, duration:.5, ease:"power3.out", transformOrigin:"50% 50%"}}, {S+.05:.2f});
tl.fromTo("#{tag}f", {{scale:1}}, {{scale:1.035, duration:{max(.2, d-.7):.2f}, ease:"none", transformOrigin:"50% 50%"}}, {S+.6:.2f});
tl.from("#{tag}g", {{scale:0, rotation:-25, duration:.45, ease:"back.out(2.2)", transformOrigin:"50% 50%"}}, {S+.3:.2f});
tl.from("#{tag}c", {{y:160, opacity:0, duration:.5, ease:"power3.out"}}, {S+.15:.2f});
tl.from("#{tag}t", {{x:-30, opacity:0, duration:.4, ease:"power3.out"}}, {S+.3:.2f});''')
            for k in range(nl):
                js.append(f'tl.from("#{tag}l{k}", {{opacity:0, y:14, duration:.4, ease:"power2.out"}}, {S+.5+k*st:.2f});')
            t0 += d

        # ---- fecho
        od = 3.0
        S = t0
        html.append(f'''
<section class="clip sc out" id="o{vi}" data-start="{S:.2f}" data-duration="{od:.2f}" data-track-index="1">
  <div class="seal" id="o{vi}s"><img class="anel" id="o{vi}a" src="assets/anel.png" alt=""><img class="sol" src="assets/sol.png" alt=""></div>
  <div class="site" id="o{vi}w">rolebelem.com</div>
  <div class="cta" id="o{vi}c">{esc(v["cta"])}</div>
</section>''')
        js.append(f'''
tl.from("#o{vi}s", {{scale:.4, opacity:0, duration:.6, ease:"back.out(1.8)", transformOrigin:"50% 50%"}}, {S+.05:.2f});
tl.fromTo("#o{vi}a", {{rotation:0}}, {{rotation:140, duration:{od:.2f}, ease:"none", transformOrigin:"50% 50%"}}, {S:.2f});
tl.from("#o{vi}w", {{y:40, opacity:0, duration:.5, ease:"power3.out"}}, {S+.3:.2f});
tl.from("#o{vi}c", {{scale:.7, opacity:0, duration:.5, ease:"back.out(1.8)", transformOrigin:"50% 50%"}}, {S+.55:.2f});''')
        t0 += od
        cortes.append((v["nome"], ini_video, t0 - ini_video))

    # flyers do leque (tamanho menor)
    for vi, v in enumerate(V):
        for ii in range(min(3, len(v["itens"]))):
            tag = f"v{vi}i{ii}"
            im = Image.open(f"{PROJ}/assets/ev/{tag}_raw.jpg")
            s = min(400 / im.width, 520 / im.height)
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            b = 8
            out = Image.new("RGBA", (im.width + 2 * b, im.height + 2 * b), (0, 0, 0, 0))
            m = Image.new("L", out.size, 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, out.width - 1, out.height - 1), 26, fill=255)
            out.paste((255, 255, 255, 255), (0, 0), m)
            m2 = Image.new("L", im.size, 0)
            ImageDraw.Draw(m2).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=255)
            out.paste(im.convert("RGBA"), (b, b), m2)
            out.save(f"{PROJ}/assets/ev/{tag}h.png")

    total = t0
    page = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family:"Instagram Sans"; src:url("assets/fonts/InstagramSans-Medium.ttf") format("truetype"); font-weight:500; }}
@font-face {{ font-family:"Instagram Sans"; src:url("assets/fonts/InstagramSans-Bold.ttf") format("truetype"); font-weight:700; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:1080px; height:1920px; overflow:hidden; background:#fffcfe; font-family:"Instagram Sans",sans-serif; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#fffcfe url("assets/papel.jpg"); }}
.sc {{ position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden; }}
.hook, .out {{ background:url("assets/papel.jpg"); }}
.pilb {{ position:absolute; left:50%; margin-left:-170px; top:262px; width:340px; height:58px; background:#030507; color:#fff; font-weight:700; font-size:28px; line-height:58px; text-align:center; letter-spacing:3px; z-index:5; }}
.hl {{ position:absolute; left:0; width:1080px; text-align:center; top:380px; font-weight:700; font-size:170px; line-height:1; color:#000; letter-spacing:-2px; white-space:nowrap; }}
.hl.h2 {{ top:570px; }}
.hl.h2 span {{ background:#ffcd3c; padding:0 28px; }}
.sub {{ position:absolute; left:150px; width:700px; top:830px; text-align:center; background:#153a87; color:#fff; font-weight:700; font-size:42px; line-height:1.15; padding:20px 26px; border-radius:30px; }}
.lq {{ position:absolute; box-shadow:0 18px 40px rgba(0,0,0,.35); border-radius:30px; }}
.bgi {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
.fly {{ position:absolute; box-shadow:0 20px 50px rgba(0,0,0,.45); }}
.badge {{ position:absolute; height:116px; padding:0 30px; background:#ffcd3c; color:#000; border-radius:58px; font-weight:700; font-size:60px; line-height:116px; text-align:center; z-index:6; border:6px solid #000; }}
.badge.dia {{ font-size:50px; }}
.card {{ position:absolute; left:60px; width:960px; background:#153a87; border-radius:38px; padding:26px 60px 16px; z-index:6; }}
.card .t {{ color:#fff; font-weight:700; font-size:50px; line-height:66px; white-space:nowrap; }}
.card .m {{ color:#bed6ff; font-weight:500; font-size:33px; line-height:52px; white-space:nowrap; }}
.card .p {{ color:#ffcd3c; font-weight:700; font-size:36px; line-height:58px; white-space:nowrap; }}
.seal {{ position:absolute; left:300px; top:420px; width:400px; height:320px; }}
.seal img {{ position:absolute; left:0; top:0; width:400px; height:320px; }}
.site {{ position:absolute; left:0; width:1000px; text-align:center; top:850px; font-weight:700; font-size:72px; color:#000; letter-spacing:-1px; }}
.cta {{ position:absolute; left:190px; width:620px; top:1020px; text-align:center; background:#153a87; color:#fff; font-weight:700; font-size:50px; line-height:1.15; padding:28px 28px; border-radius:40px; }}
</style></head><body>
<div id="root" data-composition-id="tiktok" data-start="0" data-duration="{total:.2f}" data-width="1080" data-height="1920">
{''.join(html)}
</div>
<script>
const tl = gsap.timeline({{ paused:true }});
{''.join(js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["tiktok"] = tl;
</script></body></html>'''
    open(PROJ + "/index.html", "w", encoding="utf-8").write(page)
    json.dump(cortes, open(PROJ + "/cortes.json", "w"), indent=1)
    return cortes, total


def renderizar(cortes):
    env = dict(os.environ)
    env["PATH"] = "E:\\tools\\node;E:\\tools\\ffmpeg\\bin;" + env["PATH"]
    cli = r"C:\Users\Usuario\.claude\skills\hyperframes\scripts\plugin-cli.mjs"
    subprocess.run(["E:\\tools\\node\\node.exe", cli, "render", "--output", "renders/tiktok-tudo.mp4"], cwd=PROJ, env=env, check=True)
    os.makedirs(SAIDA, exist_ok=True)
    for nome, ini, dur in cortes:
        subprocess.run(["E:\\tools\\ffmpeg\\bin\\ffmpeg.exe", "-y", "-loglevel", "error", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i",
                        PROJ + "/renders/tiktok-tudo.mp4", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-an", os.path.join(SAIDA, nome + ".mp4")], env=env, check=True)
        print("ok", nome, f"{dur:.1f}s")


if __name__ == "__main__":
    c, tot = gerar()
    print("projeto gerado:", f"{tot:.1f}s", c)
    if "--so-gerar" not in sys.argv:
        renderizar(c)

