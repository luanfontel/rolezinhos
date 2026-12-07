"""Monta app/www (o site empacotado dentro do app Android/iPhone) a partir da raiz do repositório.
Rode `python3 fonte/build.py` antes, para o index.html estar atualizado. Depois: `python montar_app.py` e `npx cap sync`.

O que muda em relação ao site:
- a agenda vem de https://rolebelem.com/agenda.json (sempre atual), com a cópia empacotada como reserva offline;
- imagens que não estão no pacote (eventos novos) caem para https://rolebelem.com/...;
- sem service worker e sem o convite "Instalar" (o app já é instalado);
- sem o botão do Google: o login do Google não abre dentro do app, então fica só @usuário e senha.
"""
import os, re, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
WWW = os.path.join(AQUI, "www")
SITE = "https://rolebelem.com/"

html = open(os.path.join(RAIZ, "index.html"), encoding="utf-8").read()

def troca(velho, novo, obrigatorio=True):
    global html
    if velho not in html:
        if obrigatorio:
            raise SystemExit("Trecho não encontrado no index.html (o build mudou?): " + velho[:70])
        return
    html = html.replace(velho, novo)

# 1) agenda sempre do site, com a cópia empacotada de reserva
troca('fetch("agenda.json",{cache:"no-cache"})',
      f'fetch("{SITE}agenda.json",{{cache:"no-cache"}}).catch(()=>fetch("agenda.json"))')
# 2) sem service worker
html = re.sub(r'if\("serviceWorker"in navigator\)addEventListener\("load",\(\)=>navigator\.serviceWorker\.register\("sw\.js"\)\.catch\(\(\)=>\{\}\)\);', "", html)
# 3) imagens ausentes do pacote caem para o site; esconde Google e o convite de instalar
extra = f'''<style>[data-glogin],.ordiv,#instalar,.instalar,#pwa-install{{display:none!important}}</style>
<script>addEventListener("error",e=>{{const i=e.target;if(i&&i.tagName==="IMG"&&!i.dataset.r){{const s=i.getAttribute("src")||"";if(s&&!/^(https?:|data:|blob:)/.test(s)){{i.dataset.r=1;i.src="{SITE}"+s.replace(/^\\.?\\//,"")}}}}}},true);</script>
'''
troca("</head>", extra + "</head>")
# o site avisa quando roda dentro do app (para ajustes futuros)
troca("<body", '<body data-app="1"', obrigatorio=False)

# pasta www
if os.path.isdir(WWW):
    shutil.rmtree(WWW)
os.makedirs(WWW)
open(os.path.join(WWW, "index.html"), "w", encoding="utf-8", newline="").write(html)
for f in ("agenda.json", "locais.json", "artistas.json", "privacidade.html", "termos.html"):
    p = os.path.join(RAIZ, f)
    if os.path.exists(p):
        shutil.copy(p, WWW)
for d in ("img", "ev", "icons"):
    shutil.copytree(os.path.join(RAIZ, d), os.path.join(WWW, d))
tot = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(WWW) for f in fs)
print(f"www pronto: {tot/1048576:.1f} MB")
