from PIL import Image, ImageDraw, ImageFont
B = "C:/Users/Usuario/Downloads/Instagram Sans Bold.ttf"
M = "C:/Users/Usuario/Downloads/Instagram Sans Medium.ttf"
BLUE = (21, 58, 135)
base = Image.open("base.webp").convert("RGB")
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
    while size > 12:
        f = ImageFont.truetype(font_path, size)
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=f) <= maxw: cur = t
            else:
                lines.append(cur); cur = w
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

def card(img, d, box, ev, foto):
    x0, y0, x1, y1 = box
    TW, TH = 134, 160
    mask = Image.new("L", (TW, TH), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, TW - 1, TH - 1), 22, fill=255)
    ph = Image.open("../" + foto).convert("RGB")
    sc = max(TW / ph.width, TH / ph.height)
    ph = ph.resize((round(ph.width * sc) + 1, round(ph.height * sc) + 1), Image.LANCZOS)
    cx, cy = (ph.width - TW) // 2, int((ph.height - TH) * 0.25)
    img.paste(ph.crop((cx, cy, cx + TW, cy + TH)), (x0 + 10, y0 + 10), mask)
    tx = x0 + 10 + TW + 16
    mw = x1 - tx - 16
    tit, hora, lugar, preco = ev
    ft, lines = fit(d, tit, B, 29, mw, 3)
    fm, ml = fit(d, f"{hora} · {lugar}", M, 20, mw, 2)
    fp = ImageFont.truetype(B, 21)
    lh_t, lh_m = int(ft.size * 1.12), int(fm.size * 1.2)
    total = len(lines) * lh_t + 8 + len(ml) * lh_m + 6 + 26
    y = y0 + (y1 - y0 - total) / 2
    for l in lines:
        d.text((tx, y), l, font=ft, fill=(255, 255, 255)); y += lh_t
    y += 8
    for l in ml:
        d.text((tx, y), l, font=fm, fill=(190, 214, 255)); y += lh_m
    y += 6
    d.text((tx, y), preco, font=fp, fill=(255, 205, 60))

def marca(img):
    paper(img, (45, 1238, 435, 1278))
    tmp = Image.new("L", (1400, 200), 0)
    ImageDraw.Draw(tmp).text((20, 10), "rolebelem.com", font=ImageFont.truetype(B, 100), fill=255, stroke_width=3, stroke_fill=255)
    tmp = tmp.crop(tmp.getbbox()).resize((357, 27), Image.LANCZOS)
    img.paste((0, 0, 0), (56, 1244), tmp)

def pagina(nome, dia, data, cat, pag, evs, fotos):
    img = base.copy()
    header(img, dia, data, cat, pag)
    marca(img)
    d = ImageDraw.Draw(img)
    for box, ev, ft in zip(boxes(), evs, fotos):
        card(img, d, box, ev, ft)
    img.save(nome)

P1 = [
 ("Sunset SEEN", "17h", "SEEN Belém, Campina", "Confira"),
 ("Noite de pagode e nostalgia", "18h", "Bar da Katedral, Reduto", "Confira no site"),
 ("Wildcats Party: High School Musical", "21h", "Studio Pub, Batista Campos", "Confira"),
 ("Sábado no Galpão 500", "20h", "Galpão 500, Campina", "Free até 23h"),
 ("Marcantes: a festa do brega", "20h", "Casa Apoena, Cidade Velha", "R$ 25 (Sympla)"),
 ("Reggae Internacional", "21h", "Açaí Biruta, Cidade Velha", "Confira"),
 ("Superfesta do Jão", "22h", "Café com Arte, Nazaré", "Confira"),
 ("Pagode é Delas", "Sábado", "Ôvibe, Nazaré", "Grátis até 22h"),
 ("Linkin Park Cover no Sesc Geek", "19h45", "SESC Doca, Reduto", "Grátis"),
 ("Ocupa Tuy: Samba Reggae", "16h30", "Tuy Cultural, Jurunas", "R$ 15"),
]
P2 = [
 ("Feira Amazônia: edição de Natal", "10h", "São José Liberto, Jurunas", "Grátis"),
 ("Feirão Dourado", "9h", "Casa Dourada, Cidade Velha", "Confira"),
 ("Amazônia Arte de Rua", "Sábado", "Casa Dourada, Cidade Velha", "Grátis"),
 ("Toró: Festival Audiovisual", "Sábado", "Sesc Ver-o-Peso, Campina", "Confira"),
 ("Festival Kids Percy Jackson", "16h30 e 19h30", "Teatro Margarida, Nazaré", "R$ 45"),
 ("Cinema Queer", "10h15", "CAIXA Cultural, Reduto", "Grátis"),
 ("Feijuca no Quintal da Rizzo", "11h30", "Batista Campos", "R$ 39,99"),
 ("Oficina de pandeiro", "14h", "Mairi, Cidade Velha", "Grátis"),
 ("19ª Corrida do Marinheiro", "17h", "Praça Felipe Patroni", "Confira"),
 ("Luz: Centro de Dança Ana Unger", "19h", "Theatro da Paz, Campina", "R$ 80 a R$ 360"),
]
P3 = [
 ("64º Circular Campina–Cidade Velha", "8h30", "Praça do Carmo", "Grátis"),
 ("Projeto Circular", "11h", "Casa Apoena, Cidade Velha", "Grátis até 19h"),
 ("Feira Viva no Circular", "9h", "Vila Prana, Reduto", "Grátis"),
 ("Feira da Nipo: última do ano", "9h", "Nipo-Brasileira, São Brás", "Grátis"),
 ("Cosplay Con (2ª edição)", "9h", "Doca, Reduto", "1 brinquedo novo"),
 ("Troca de Cartas Pokémon", "9h", "Praça da República, Campina", "Grátis"),
 ("Batucada Beco do Carmo", "16h", "Beco do Carmo, Cidade Velha", "Grátis"),
 ("Sunset do Maneva + convidados", "16h", "NaBêra Bar, Cidade Velha", "Tickzi"),
 ("Samba com Mariza Black", "14h", "Quintal da Rizzo, Batista Campos", "Confira"),
 ("After do Galpão 500", "Domingo", "Galpão 500, Campina", "Free até 23h"),
]
F1 = ["ev/ig_DggQez9DRTW.jpg","ev/ig_DgXreMAEY7X.jpg","ev/ig_DgdggdQGyYi.jpg","ev/ig_Dgfg8tyxRWD.jpg","ev/ig_DgOVWvtxnkk.jpg","ev/acai_biruta.jpg","ev/cafe_com_arte.jpg","ev/ig_Dgap09Nva_r.jpg","ev/ig_DgcvGz8tJsz.jpg","ev/ig_DgbEd0YlfpS.jpg"]
F2 = ["ev/ig_DgVJvG1xYCs.jpg","ev/ig_DgI-67fNFj3.jpg","ev/web_3440232c1f.jpg","ev/web_ffecd2df11.jpg","ev/logo_margarida.jpg","ev/web_78806f3178.jpg","ev/ig_Dgbop34BIHQ.jpg","ev/web_57b5f80d71.jpg","ev/corrida_marinheiro.jpg","ev/logo_theatro_paz.jpg"]
F3 = ["ev/web_a0b8d95eb5.jpg","ev/ig_DgXebtqEX39.jpg","ev/feira_o.jpg","ev/ig_DgWCaO9NbXb.jpg","ev/ig_De9FkXLvQRc.jpg","ev/ig_DgXo42jgYTM.jpg","ev/web_1a1c6702ba.jpg","ev/ig_DgduP7-OX7B.jpg","ev/ig_DgboBhThD22.jpg","ev/ig_DgdXfCDgPlU.jpg"]
pagina("pagina1.png", "SÁBADO", "5 DE DEZEMBRO", ("FESTAS", "E MÚSICA"), "01/03", P1, F1)
pagina("pagina2.png", "SÁBADO", "5 DE DEZEMBRO", ("FEIRAS", "E CULTURA"), "02/03", P2, F2)
pagina("pagina3.png", "DOMINGO", "6 DE DEZEMBRO", ("FEIRAS", "E FESTAS"), "03/03", P3, F3)
print("ok")
