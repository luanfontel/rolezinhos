import json,re,os,sys,shutil
# Uso (na raiz do repositÃ³rio):  python3 fonte/build.py
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE; OUT=os.path.dirname(HERE)
src=open(os.path.join(W,'roles-em-belem.html'),encoding='utf8').read()
ev=json.load(open(os.path.join(W,'eventos.json'),encoding='utf8'))
LOCAL={'oficina-para-na-cuia':'oficina_o','geekzada':'geek_o','feira-viva':'feira_o','cine-libero':'cine_o','balacool-6anos':'bal6','balacool-rodizio':'logo_balacool','studiopub-rodizio':'logo_studiopub','studiopub-nelinho':'nelinho','bruno-sutter-ozzy':'bruno_sutter','blackdog-sabado':'dj_clecio','blackdog-faladidico':'faladidico','blackdog-reggaetown':'reggaetown','psica-2026':'psica','hot-classics':'hangar','mundo-psicodelico':'marine','egua-board-game':'jack_garage','reggae-acai-biruta':'acai_biruta','this-is-michael':'teatro_sesi','superfesta-jao':'cafe_com_arte','corrida-marinheiro':'corrida_marinheiro','amazon-bbq-fest':'amazon_bbq','chris-martin-theatro':'chris_martin','brasil-encantado':'logo_theatro_paz','luz-ana-unger':'logo_theatro_paz','lago-dos-cisnes':'logo_theatro_paz','quebra-nozes-noite-magica':'logo_theatro_paz','quebra-nozes-devaneio':'logo_theatro_paz','festival-kids':'logo_margarida','percy-jackson':'logo_margarida','blackdog-redhot':'felipe_proenca','hitlegends':'hit','washoku':'washoku'}
# credito da foto (perfil de onde veio a imagem). Fotos de flyers do Instagram seguem creditadas a fonte do evento.
CRED={'nelinho':'@nelinhobrasil','bruno_sutter':'@brunosutter','dj_clecio':'@dj.clecio','felipe_proenca':'@felipe.proenca','faladidico':'@faladidico','reggaetown':'@bandareggaetown','logo_studiopub':'@studiopubbelem','logo_balacool':'@balacoolbar','psica':'@festivalpsica','hangar':'@hangar_pa','marine':'@espaconautico','jack_garage':'@jack.garage','acai_biruta':'@acaibiruta','cafe_com_arte':'@cafecomarte','amazon_bbq':'@amazonbbqfest','corrida_marinheiro':'@vamucorrer.com.br','teatro_sesi':'SESI ParÃ¡ (sesipa.org.br)','chris_martin':'@theatrodapazoficial','logo_theatro_paz':'@theatrodapazoficial','logo_margarida':'@teatromargaridaschivasappa'}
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
 'if(L.length){EV=L;REAL=true;META=A.meta||null}renderHome();renderFav();renderConv();renderStatus();if(tab==="buscar")renderSearch()}).catch(e=>console.error(e))})();\n')
src=src.replace(b,static+b)
head='<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Rolezinhos Â· RegiÃ£o Metropolitana de BelÃ©m</title><meta name="description" content="RolÃªs, eventos e lugares em BelÃ©m do ParÃ¡."><meta http-equiv="Content-Security-Policy" content="object-src \'none\'; base-uri \'none\'; form-action \'self\'"><meta name="referrer" content="strict-origin-when-cross-origin"><style>:root{color-scheme:light}body{margin:0;background:#fff}</style></head><body>\n'
tail='\n<script type="application/json" id="agenda">'+data+'</script>\n</body></html>\n'
# agenda script must exist before app script runs: put it at the top of body instead
html=head+src+'\n</body></html>\n'
os.makedirs(OUT,exist_ok=True)
open(os.path.join(OUT,'index.html'),'w',encoding='utf8').write(html)
# img/ e ev/ ficam direto na raiz do repositÃ³rio (fotos novas vÃ£o lÃ¡)
shutil.copy(os.path.join(W,'locais.json'),os.path.join(OUT,'locais.json'))
if os.path.exists(os.path.join(W,'artistas.json')): shutil.copy(os.path.join(W,'artistas.json'),os.path.join(OUT,'artistas.json'))
open(os.path.join(OUT,'agenda.json'),'w',encoding='utf8').write(json.dumps({'eventos':ev,'meta':{'atualizadoEm':'2026-12-02T17:05:00-03:00'}},ensure_ascii=False,indent=1))
print('ok',len(html))
