import json,re,os,sys,shutil
# Uso (na raiz do repositório):  python3 fonte/build.py
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE; OUT=os.path.dirname(HERE)
src=open(os.path.join(W,'roles-em-belem.html'),encoding='utf8').read()
ev=json.load(open(os.path.join(W,'eventos.json'),encoding='utf8'))
LOCAL={'oficina-para-na-cuia':'oficina_o','geekzada':'geek_o','feira-viva':'feira_o','cine-libero':'cine_o','balacool-6anos':'bal6','balacool-rodizio':'logo_balacool','studiopub-nelinho':'nelinho','bruno-sutter-ozzy':'bruno_sutter','blackdog-sabado':'dj_clecio','blackdog-faladidico':'faladidico','psica-2026':'psica','hot-classics':'hot_classics','mundo-psicodelico':'marine','egua-board-game':'jack_garage','reggae-acai-biruta':'acai_biruta','this-is-michael':'teatro_sesi','superfesta-jao':'cafe_com_arte','corrida-marinheiro':'corrida_marinheiro','amazon-bbq-fest':'amazon_bbq','chris-martin-theatro':'chris_martin','apoena-lambateria':'felix_robatto','apoena-quartastropikais':'layse','apoena-recordar':'carla_costta','ovibe-nacasinha':'marina_leones','studiopub-pinkfloyd':'pink_project','ovibe-resenhajulliana':'julliana_franco','brasil-encantado':'logo_theatro_paz','luz-ana-unger':'logo_theatro_paz','lago-dos-cisnes':'logo_theatro_paz','quebra-nozes-noite-magica':'logo_theatro_paz','quebra-nozes-devaneio':'logo_theatro_paz','festival-kids':'logo_margarida','percy-jackson':'logo_margarida','hitlegends':'hit','washoku':'washoku'}
# credito da foto (perfil de onde veio a imagem). Fotos de flyers do Instagram seguem creditadas a fonte do evento.
CRED={'nelinho':'@nelinhobrasil','bruno_sutter':'@brunosutter','dj_clecio':'@dj.clecio','felipe_proenca':'@felipe.proenca','faladidico':'@faladidico','reggaetown':'@bandareggaetown','logo_studiopub':'@studiopubbelem','logo_balacool':'@balacoolbar','psica':'@festivalpsica','hangar':'@hangar_pa','marine':'@espaconautico','jack_garage':'@jack.garage','acai_biruta':'@acaibiruta','cafe_com_arte':'@cafecomarte','amazon_bbq':'@amazonbbqfest','corrida_marinheiro':'@vamucorrer.com.br','teatro_sesi':'SESI Pará (sesipa.org.br)','chris_martin':'@theatrodapazoficial','hot_classics':'@hotclassics','felix_robatto':'@felixrobatto','layse':'@laysemusica','carla_costta':'@carlacosttaoficial','marina_leones':'@marinaeosleones','pink_project':'@pinkprojectbr','julliana_franco':'@jullianafranco','logo_theatro_paz':'@theatrodapazoficial','logo_margarida':'@teatromargaridaschivasappa'}
# base de locais embutida no app: sempre gerada de locais.json (campos usados pelo app)
KL=['id','nome','descricao','cidade','bairro','endereco','categoria_principal','tipos_de_role','instagram_url','site_url','google_maps_url','telefone','status_de_verificacao','possui_programacao_recorrente','entrada_gratuita','observacoes','data_da_ultima_verificacao','acesso','uso','pl_id','unidade_de','foto']
_L=json.load(open(os.path.join(W,'locais.json'),encoding='utf8'))['locais']
# Regra do dono (03/12/2026): locais vindos do Google Maps (loc111 em diante) só aparecem no app quando têm Instagram. Seguem em locais.json.
_L=[l for l in _L if l.get('instagram_url') or int(l['id'][3:])<111 or l.get('status_de_verificacao')=='tripadvisor_turistico']
_line='const LOC='+json.dumps([{k:l.get(k) for k in KL} for l in _L],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';'
src,_n=re.subn(r'^const LOC=\[[^\n]*?\];(?=\r?$)',lambda m:_line,src,count=1,flags=re.M)
assert _n==1,'linha const LOC nao encontrada'
miss=[]
for e in ev:
    f=None; e.pop('imgn',None)
    for k,v in LOCAL.items():
        if e['id'].startswith(k):
            f='ev/%s.jpg'%v
            if v in CRED: e['imgn']=CRED[v]
    if not f:
        m=re.search(r'/(?:p|reel)/([\w-]+)/',e.get('fonte',''))
        if m and os.path.exists(os.path.join(OUT,'ev','ig_%s.jpg'%m.group(1))): f='ev/ig_%s.jpg'%m.group(1)
    if not f and e.get('flyer') and os.path.exists(os.path.join(OUT,e['flyer'])): f=e['flyer']
    if f: e['img']=f
    else:
        if e.get('img'): miss.append(e['id'])
        e.pop('img',None)
print('sem foto mapeada (tinha blob):',miss)
data=json.dumps({'eventos':ev,'meta':{'atualizadoEm':'2026-12-02T17:05:00-03:00'}},ensure_ascii=False).replace('<','\\u003c')
a='const safeUrl=u=>typeof u==="string"&&(/^https:\\/\\//.test(u)||/^\\/_blob\\/[\\w-]+$/.test(u))?u:"";'
assert a in src
src=src.replace(a,'const safeUrl=u=>typeof u==="string"&&(/^https:\\/\\//.test(u)||/^\\/_blob\\/[\\w-]+$/.test(u)||/^ev\\/[\\w.-]+$/.test(u))?u:"";')
b='(async()=>{try{const db=await window.claude?.use?.("db");if(!db)return;'
assert b in src
static=('(()=>{fetch("agenda.json",{cache:"no-cache"}).then(r=>r.json()).then(A=>{'
 'const L=(A.eventos||[]).map(o=>{const{id,...d}=o;return toEv({id:String(id),data:()=>d})}).filter(e=>e.t&&e.off>=0&&e.off<=60).sort((a,c)=>a.off-c.off||(parseInt(a.hora)||99)-(parseInt(c.hora)||99));'
 'if(L.length){setEV(L);REAL=true;META=A.meta||null}renderHome();renderFav();renderConv();renderStatus();if(tab==="buscar")renderSearch()}).catch(e=>console.error(e))})();\n')
src=src.replace(b,static+b)
head='<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Rolê Belém · Região Metropolitana de Belém</title><meta name="description" content="Rolês, eventos e lugares em Belém do Pará."><meta http-equiv="Content-Security-Policy" content="object-src \'none\'; base-uri \'none\'; form-action \'self\'; upgrade-insecure-requests"><script>if(location.protocol==="http:"&&/(^|\\.)rolebelem\\.com$|\\.github\\.io$/.test(location.hostname))location.replace("https://"+location.host+location.pathname+location.search+location.hash)</script><meta name="referrer" content="strict-origin-when-cross-origin"><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0e1628"><link rel="icon" href="icons/icon-192.png"><link rel="apple-touch-icon" href="icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Rolê Belém"><meta name="apple-mobile-web-app-status-bar-style" content="default"><style>:root{color-scheme:dark}body{margin:0;background:#0e1628}</style></head><body>\n'
tail='\n<script type="application/json" id="agenda">'+data+'</script>\n</body></html>\n'
# agenda script must exist before app script runs: put it at the top of body instead
# PWA: registra o service worker e mostra o convite "Instalar". Só no site (não vai pro artifact do claude.ai).
PWA=r'''<style>
#pwa{position:fixed;left:12px;right:12px;bottom:calc(84px + env(safe-area-inset-bottom));margin:0 auto;max-width:420px;z-index:60;background:#fff;color:#111;border:1px solid #e3e3e8;border-radius:16px;box-shadow:0 8px 28px rgba(0,0,0,.18);padding:12px 14px;display:flex;align-items:center;gap:12px;font:14px/1.35 system-ui,sans-serif}
#pwa[hidden]{display:none}
#pwa img{width:40px;height:40px;border-radius:10px;flex:none}
#pwa .t{flex:1;min-width:0}
#pwa .t b{display:block;font-size:14px}
#pwa .t span{display:block;color:#555;font-size:12.5px}
#pwa button{font:inherit;border:0;border-radius:10px;cursor:pointer}
#pwa .go{background:#1a6ff0;color:#fff;padding:9px 14px;font-weight:700}
#pwa .x{background:transparent;color:#777;font-size:20px;padding:4px 8px}
@media (min-width:900px){#pwa{left:auto;right:20px;bottom:20px;margin:0}}
</style>
<div id="pwa" hidden><img src="icons/icon-192.png" alt=""><div class="t"><b>Instalar o Rolê Belém</b><span id="pwa-s">Abre direto da tela inicial, em tela cheia.</span></div><button class="go" id="pwa-go" type="button">Instalar</button><button class="x" id="pwa-x" type="button" aria-label="Fechar">×</button></div>
<script>
(()=>{
if(!/^https?:$/.test(location.protocol)||/claude\.ai$|claudeusercontent\.com$/.test(location.hostname))return;
if("serviceWorker"in navigator)addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}));
const box=document.getElementById("pwa"),go=document.getElementById("pwa-go"),sub=document.getElementById("pwa-s");
const standalone=matchMedia("(display-mode: standalone)").matches||navigator.standalone===true;
const KEY="pwa-dispensado",dism=()=>{try{return Date.now()-(+localStorage.getItem(KEY)||0)<3*864e5}catch(e){return false}};
if(standalone||dism())return;
let ev=null;
const show=()=>{box.hidden=false};
addEventListener("beforeinstallprompt",e=>{e.preventDefault();ev=e;setTimeout(show,4000)});
addEventListener("appinstalled",()=>{box.hidden=true});
const ua=navigator.userAgent,ios=/iphone|ipad|ipod/i.test(ua),android=/android/i.test(ua);
if(ios){sub.textContent="Toque em Compartilhar (□↑) e depois em Adicionar à Tela de Início.";go.hidden=true;setTimeout(show,4000)}
else if(android){setTimeout(()=>{if(!ev){sub.textContent="Abra o menu ⋮ do navegador e toque em Instalar app ou Adicionar à tela inicial.";go.hidden=true;show()}},7000)}
go.onclick=async()=>{if(!ev)return;ev.prompt();try{await ev.userChoice}catch(e){}ev=null;box.hidden=true};
document.getElementById("pwa-x").onclick=()=>{box.hidden=true;try{localStorage.setItem(KEY,Date.now())}catch(e){}};
})();
</script>
'''
html=head+src+'\n'+PWA+'</body></html>\n'
os.makedirs(OUT,exist_ok=True)
open(os.path.join(OUT,'index.html'),'w',encoding='utf8').write(html)
# img/ e ev/ ficam direto na raiz do repositório (fotos novas vão lá)
shutil.copy(os.path.join(W,'locais.json'),os.path.join(OUT,'locais.json'))
if os.path.exists(os.path.join(W,'artistas.json')): shutil.copy(os.path.join(W,'artistas.json'),os.path.join(OUT,'artistas.json'))
open(os.path.join(OUT,'agenda.json'),'w',encoding='utf8').write(json.dumps({'eventos':ev,'meta':{'atualizadoEm':'2026-12-02T17:05:00-03:00'}},ensure_ascii=False,indent=1))
# service worker com versão = hash do conteúdo (muda a cada build e renova o cache)
import hashlib
ver=hashlib.sha1((html+open(os.path.join(OUT,'agenda.json'),encoding='utf8').read()).encode('utf8')).hexdigest()[:10]
open(os.path.join(OUT,'sw.js'),'w',encoding='utf8',newline='\n').write(open(os.path.join(W,'sw.js'),encoding='utf8').read().replace('__V__',ver))
print('ok',len(html),'sw',ver)
