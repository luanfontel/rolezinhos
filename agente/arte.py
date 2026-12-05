"""Desenha as páginas do carrossel (1080x1350) sobre o modelo do Rolê Belém."""
import os
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
B = os.path.join(AQUI, "assets", "fonts", "InstagramSans-Bold.ttf")
M = os.path.join(AQUI, "assets", "fonts", "InstagramSans-Medium.ttf")
BLUE = (21, 58, 135)
base = Image.open(os.path.join(AQUI, "assets", "base.webp")).convert("RGB")
band = base.crop((0, 8, 1080, 40))


def paper(img, box):
    x0, y0, x1, y1 = box
    for y in range(y0, y1, 32):
        img.paste(band.crop((x0, 0, x1, min(32, y1 - y))), (x0, y))


def boxes():
    out = []
    for y in [178, 379, 581, 783, 984]:
        out.append((55, y, 530, y + 180))
        out.append((549, y, 1024, y + 180))
    return out


def fit(draw, text, font_path, size, maxw, maxlines):
    f, lines = None, []
    while size > 12:
        f = ImageFont.truetype(font_path, size)
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=f) <= maxw:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        if len(lines) <= maxlines and all(draw.textlength(l, font=f) <= maxw for l in lines):
            return f, lines
        size -= 1
    return f, lines


def header(img, dia, data, cat, pag):
    d = ImageDraw.Draw(img)
    paper(img, (45, 60, 490, 150))
    paper(img, (790, 60, 1040, 150))
    f = ImageFont.truetype(B, 150)
    tmp = Image.new("L", (1400, 260), 0)
    ImageDraw.Draw(tmp).text((20, 10), dia, font=f, fill=255, stroke_width=7, stroke_fill=255)
    tmp = tmp.crop(tmp.getbbox()).resize((415, 68), Image.LANCZOS)
    img.paste((0, 0, 0), (55, 70), tmp)
    d.rectangle((505, 89, 729, 116), fill=(3, 5, 7))
    ff = ImageFont.truetype(B, 22)
    w = d.textlength(data, font=ff)
    d.text((617 - w / 2, 102), data, font=ff, fill=(255, 255, 255), anchor="lm")
    fc = ImageFont.truetype(B, 27)
    d.text((802, 86), cat[0], font=fc, fill=BLUE, anchor="lm")
    d.text((802, 110), cat[1], font=fc, fill=BLUE, anchor="lm")
    paper(img, (945, 1245, 1035, 1285))
    d.text((990, 1264), pag, font=ImageFont.truetype(M, 26), fill=(0, 0, 0), anchor="mm")


def marca(img):
    paper(img, (45, 1238, 435, 1278))
    tmp = Image.new("L", (1400, 200), 0)
    ImageDraw.Draw(tmp).text((20, 10), "rolebelem.com", font=ImageFont.truetype(B, 100), fill=255,
                             stroke_width=3, stroke_fill=255)
    tmp = tmp.crop(tmp.getbbox()).resize((357, 27), Image.LANCZOS)
    img.paste((0, 0, 0), (56, 1244), tmp)


def card(img, d, box, ev):
    x0, y0, x1, y1 = box
    TW, TH = 134, 160
    mask = Image.new("L", (TW, TH), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, TW - 1, TH - 1), 22, fill=255)
    ph = Image.open(os.path.join(RAIZ, ev["foto"])).convert("RGB")
    sc = max(TW / ph.width, TH / ph.height)
    ph = ph.resize((round(ph.width * sc) + 1, round(ph.height * sc) + 1), Image.LANCZOS)
    cx, cy = (ph.width - TW) // 2, int((ph.height - TH) * 0.25)
    img.paste(ph.crop((cx, cy, cx + TW, cy + TH)), (x0 + 10, y0 + 10), mask)
    tx = x0 + 10 + TW + 16
    mw = x1 - tx - 16
    ft, lines = fit(d, ev["t"], B, 29, mw, 3)
    fm, ml = fit(d, f'{ev["hora"]} · {ev["lugar"]}', M, 20, mw, 2)
    fp = ImageFont.truetype(B, 21)
    lh_t, lh_m = int(ft.size * 1.12), int(fm.size * 1.2)
    total = len(lines) * lh_t + 8 + len(ml) * lh_m + 6 + 26
    y = y0 + (y1 - y0 - total) / 2
    for l in lines:
        d.text((tx, y), l, font=ft, fill=(255, 255, 255))
        y += lh_t
    y += 8
    for l in ml:
        d.text((tx, y), l, font=fm, fill=(190, 214, 255))
        y += lh_m
    y += 6
    d.text((tx, y), ev["preco"], font=fp, fill=(255, 205, 60))


AZUL_DATA = (16, 94, 217)
# caixa azul da data nos modelos de capa e fim: (modelo, caixa, altura das letras, largura relativa do texto)
_DATA_BOX = {
    "capa": ("capa.webp", (411, 732, 878, 821), 40, 0.85 * 390, 756),
    "fim": ("fim.webp", (147, 290, 589, 374), 37, 0.85 * 368, 312),
}


def _troca_data(destino, chave, texto):
    """Troca só o texto da data no modelo; todo o resto da arte fica intacto."""
    arq, (x0, y0, x1, y1), cap, larg, topo = _DATA_BOX[chave]
    img = Image.open(os.path.join(AQUI, "assets", arq)).convert("RGB")
    d = ImageDraw.Draw(img)
    d.rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), fill=AZUL_DATA)
    tmp = Image.new("L", (1800, 260), 0)
    ImageDraw.Draw(tmp).text((20, 20), texto, font=ImageFont.truetype(B, 110), fill=255,
                             stroke_width=2, stroke_fill=255)
    tmp = tmp.crop(tmp.getbbox())
    largura = min(round(larg * len(texto) / 17), x1 - x0 - 40)
    tmp = tmp.resize((largura, cap), Image.LANCZOS)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    img.paste((255, 255, 255), (cx - largura // 2, cy - cap // 2 - 1), tmp)
    img.save(destino, quality=95)


def capa(destino, texto_data):
    _troca_data(destino, "capa", texto_data)


def fim(destino, texto_data):
    _troca_data(destino, "fim", texto_data)


def pagina(destino, pg, n, total):
    img = base.copy()
    header(img, pg["dia"], pg["data"], pg["cat"], f"{n:02d}/{total:02d}")
    marca(img)
    d = ImageDraw.Draw(img)
    for box, ev in zip(boxes(), pg["itens"]):
        card(img, d, box, ev)
    img.convert("RGB").save(destino, quality=95)
