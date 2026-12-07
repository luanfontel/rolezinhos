"""Gera ícones e telas de abertura (splash) do app a partir do mascote do site (icons/icon-maskable-512.png).
Rode uma vez depois de `npx cap add android/ios`, ou de novo se o mascote mudar."""
import os
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
fonte = Image.open(os.path.join(RAIZ, "icons", "icon-maskable-512.png")).convert("RGB")
RES = os.path.join(AQUI, "android", "app", "src", "main", "res")

# Android: ícone padrão, redondo e primeiro plano do ícone adaptativo (108 dp)
for dens, px in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
    d = os.path.join(RES, "mipmap-" + dens)
    if not os.path.isdir(d):
        continue
    ic = fonte.resize((px, px), Image.LANCZOS)
    ic.save(os.path.join(d, "ic_launcher.png"))
    m = Image.new("L", (px, px), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse((0, 0, px - 1, px - 1), fill=255)
    r = Image.new("RGBA", (px, px), (255, 255, 255, 0))
    r.paste(ic, (0, 0), m)
    r.save(os.path.join(d, "ic_launcher_round.png"))
    fg = int(px * 108 / 48)
    fonte.resize((fg, fg), Image.LANCZOS).save(os.path.join(d, "ic_launcher_foreground.png"))

# Splash: fundo branco com o mascote ao centro, no tamanho de cada arquivo existente
def splash(w, h):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    lado = int(min(w, h) * 0.38)
    s = fonte.resize((lado, lado), Image.LANCZOS)
    im.paste(s, ((w - lado) // 2, (h - lado) // 2))
    return im

for nome in os.listdir(RES):
    if nome.startswith("drawable"):
        p = os.path.join(RES, nome, "splash.png")
        if os.path.exists(p):
            w, h = Image.open(p).size
            splash(w, h).save(p)

IOS = os.path.join(AQUI, "ios", "App", "App", "Assets.xcassets")
if os.path.isdir(IOS):
    fonte.resize((1024, 1024), Image.LANCZOS).save(os.path.join(IOS, "AppIcon.appiconset", "AppIcon-512@2x.png"))
    sp = os.path.join(IOS, "Splash.imageset")
    for f in os.listdir(sp):
        if f.endswith(".png"):
            w, h = Image.open(os.path.join(sp, f)).size
            splash(w, h).save(os.path.join(sp, f))
print("ícones e splash gerados")
