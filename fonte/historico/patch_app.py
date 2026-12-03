import json, sys
F, J = sys.argv[1], sys.argv[2]
s = open(F, encoding="utf8").read()
data = json.load(open(J))["locais"]
KEEP = ["id", "nome", "descricao", "cidade", "bairro", "endereco", "categoria_principal", "tipos_de_role", "instagram_url", "site_url",
        "google_maps_url", "telefone", "status_de_verificacao", "possui_programacao_recorrente", "entrada_gratuita", "observacoes",
        "data_da_ultima_verificacao", "acesso", "uso", "pl_id", "unidade_de", "foto"]
loc = json.dumps([{k: r[k] for k in KEEP} for r in data], ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old[:80], s.count(old))
    s = s.replace(old, new)

# 1) HTML da seção
rep('<div class="list" id="plist"></div>',
    '<div class="list" id="plist"></div>\n        <h3 style="margin-top:26px">Espaços da cidade <small id="lcount"></small></h3>\n'
    '        <p class="note" style="margin:-4px 0 10px">Complexos, centros culturais, centros de eventos, jardins e espaços da Grande Belém</p>\n'
    '        <div class="chips row" id="lfil" style="margin-bottom:12px"></div>\n        <div class="list" id="llist"></div>')
# 2) foto: sem foto do local, não usar foto genérica
rep('const phOf=e=>{if(e.img)', 'const phOf=e=>{if(e.noph)return null;if(e.img)')
# 3) fotos de locais como fallback de eventos
rep('const VEN=[', 'const VEN=[[/hangar/i,"loc07"],[/vila container/i,"loc03"],[/kosei/i,"loc05"],[/benedito nunes/i,"loc10"],[/garden 821/i,"loc34"],')
# 4) dados + funções
JS = r'''const LOC=__LOC__;
const LCAT={"Complexo gastronômico":"gastro","Espaço cultural":"cultura","Jardim e espaço verde":"manha","Parque público":"manha","Centro de eventos":"festival","Centro de convenções":"festival","Espaço independente":"cultura","Sítio ou chácara":"festival","Mercado e feira":"feira","Espaço turístico":"cultura"};
LOC.forEach(l=>{if(l.foto)PHOTO[l.id]=[l.foto.arquivo,l.foto.credito,l.foto.licenca,l.foto.url]});
const LSHOW=l=>!l.unidade_de&&!l.pl_id&&l.status_de_verificacao!=="inactive"&&!(["address_pending","operation_pending"].includes(l.status_de_verificacao)&&!l.instagram_url&&!l.site_url);
const LF=[["todos","Todos"],["publico","Públicos"],["privado","Privados"],["prog","Com programação"],["eventos","Só com evento"],["aluguel","Espaços de festa"]];
const lTest=(l,k)=>k==="aluguel"?l.uso==="aluguel":l.uso!=="aluguel"&&(k==="todos"||(k==="publico"?l.acesso==="publico":k==="privado"?l.acesso==="privado":k==="prog"?l.possui_programacao_recorrente===true:l.uso==="eventos"&&!l.possui_programacao_recorrente));
const lArt=(l,cls)=>art(l.foto?{id:l.id,cat:LCAT[l.categoria_principal],lugar:l.nome,g:l.categoria_principal}:{id:"nf"+l.id,cat:LCAT[l.categoria_principal],lugar:l.nome,g:l.categoria_principal,noph:1},cls);
const LST={verified:"",social_pending:"Instagram a confirmar",address_pending:"Endereço a confirmar",operation_pending:"Funcionamento a confirmar",inactive:"Encerrado"};
const lUso=l=>l.uso==="aluguel"?"Espaço de aluguel":l.possui_programacao_recorrente?"Programação recorrente":l.uso==="eventos"?"Só com evento":"Aberto pra visitar";
const lBad=l=>[[l.acesso==="publico"?"Público":"Privado"],[lUso(l),l.possui_programacao_recorrente?"m":""],[LST[l.status_de_verificacao]]].filter(b=>b[0]).map(b=>`<span${b[1]?` class="${b[1]}"`:""}>${esc(b[0])}</span>`).join("");
const lOnde=l=>[l.bairro,l.cidade].filter(Boolean).join(", ");
const lItem=l=>`<button class="item" data-loc="${esc(l.id)}">${lArt(l,"thumb")}<span class="txt"><strong>${esc(l.nome)}</strong><span class="sub">${esc(lOnde(l))} · ${esc(l.categoria_principal)}</span><span class="badges">${lBad(l)}</span></span></button>`;
let lfs="todos",lall=false;
function renderLoc(){const S=LOC.filter(LSHOW),L=S.filter(l=>lTest(l,lfs)),V=lall?L:L.slice(0,6);
  $("lcount").textContent=S.filter(l=>l.uso!=="aluguel").length+" espaços";
  $("lfil").innerHTML=LF.map(([k,t])=>`<button class="chip${lfs===k?" on":""}" data-lf="${k}" aria-pressed="${lfs===k}">${t}<small style="opacity:.7">${S.filter(l=>lTest(l,k)).length}</small></button>`).join("");
  $("llist").innerHTML=(lfs==="aluguel"?`<p class="note" style="margin:0 0 10px">Espaços alugados para festas e eventos privados. Só viram rolê quando tem evento aberto ao público.</p>`:"")+V.map(lItem).join("")+(L.length>6?`<button class="btn" data-lall style="width:100%">${lall?"Mostrar menos":"Ver todos os "+L.length+" espaços"}</button>`:"")}
const lLinks=l=>[l.instagram_url?`<a class="btn" href="${esc(l.instagram_url)}" target="_blank" rel="noopener">Instagram</a>`:"",l.site_url?`<a class="btn" href="${esc(l.site_url)}" target="_blank" rel="noopener">Site oficial</a>`:""].join("");
const lEvs=l=>{const k=nrm(l.nome.split(" — ")[0]);return EV.filter(e=>{const p=nrm(e.lugar);return p&&(p.includes(k)||k.includes(p))}).slice(0,4)};
function openLoc(id){const l=LOC.find(x=>x.id===id);if(!l)return;const sh=$("sheet"),ph=PHOTO[l.id],E=lEvs(l);
  const onde=[l.endereco,l.bairro,l.cidade].filter(Boolean).join(", "),ent=l.entrada_gratuita===true?"Grátis":l.entrada_gratuita===false?"Pago":"Confira no perfil oficial";
  const ag=l.uso==="aluguel"?"Espaço de aluguel: só abre com evento":l.possui_programacao_recorrente?"Tem programação recorrente":l.uso==="eventos"?"Recebe eventos em datas específicas":"Aberto pra visitar (confira o horário)";
  const dt=l.data_da_ultima_verificacao.split("-").reverse().join("/");
  sh.innerHTML=`<div class="panel" role="dialog" aria-label="${esc(l.nome)}"><div style="position:relative">${lArt(l)}${ph&&ph[3]?`<a class="credit" href="${esc(ph[3])}" target="_blank" rel="noopener">Foto: ${esc(ph[1])} · ${esc(ph[2])}</a>`:""}<button class="close" data-close aria-label="Fechar">×</button></div><div class="body"><h4>${esc(l.nome)}</h4><span class="sub">${esc(l.categoria_principal)} · ${l.acesso==="publico"?"Espaço público":"Espaço privado"}</span><span class="badges" style="margin-bottom:10px">${lBad(l)}</span>
  <dl class="facts"><dt>Onde</dt><dd><a class="addr" href="${esc(l.google_maps_url)}" target="_blank" rel="noopener">${IC.pin}<span>${esc(onde)}<small>${l.endereco&&l.status_de_verificacao!=="address_pending"?"Abrir no Google Maps":"Endereço a confirmar · buscar no Google Maps"}</small></span></a></dd><dt>Agenda</dt><dd>${esc(ag)}</dd><dt>Entrada</dt><dd>${esc(ent)}</dd>${l.telefone?`<dt>Contato</dt><dd>${esc(l.telefone)}</dd>`:""}<dt>Rolês</dt><dd>${esc(l.tipos_de_role.join(", "))}</dd></dl><p style="margin:0">${esc(l.descricao)}</p>${l.observacoes?`<p class="note" style="margin-top:8px">${esc(l.observacoes)}</p>`:""}
  ${lLinks(l)?`<div class="acts" style="margin-top:16px">${lLinks(l)}</div>`:""}${E.length?`<h3 style="margin-top:18px">Próximos rolês aqui</h3><div class="list">${E.map(item).join("")}</div>`:""}<p class="note" style="margin-top:12px">Dados ${l.status_de_verificacao==="verified"?"verificados":"parcialmente verificados"} em ${esc(dt)}. Horários e eventos mudam: confira no perfil oficial antes de ir.</p></div></div>`;
  sh.hidden=false}
function plLoc(p){const L=LOC.filter(l=>l.pl_id===p.id);if(!L.length)return "";const m=L.find(l=>!l.unidade_de)||L[0],par=m.unidade_de?LOC.find(x=>x.id===m.unidade_de):null,kids=LOC.filter(x=>x.unidade_de===m.id);
  return (lLinks(m)?`<div class="acts" style="margin-top:10px">${lLinks(m)}</div>`:"")+(kids.length?`<p class="note" style="margin-top:10px">No mesmo passeio: ${kids.map(k=>esc(k.nome)).join(" · ")}.</p>`:"")+(par?`<p class="note" style="margin-top:10px">Faz parte do ${esc(par.nome)}: ${esc(m.descricao)}</p>`:"")+(m.observacoes&&!par&&!kids.length?`<p class="note" style="margin-top:10px">${esc(m.observacoes)}</p>`:"")}
'''.replace("__LOC__", loc)
rep('function openPl(id){', JS + 'function openPl(id){')
rep('${p.tags.length&&p.lat!=null?`<button class="redo" data-pltour', '${plLoc(p)}${p.tags.length&&p.lat!=null?`<button class="redo" data-pltour')
# 5) home e cliques
rep('  renderPlaces();renderTur();renderQ();', '  renderPlaces();renderLoc();renderTur();renderQ();')
rep('  if(D.pl)return openPl(+D.pl);', '  if(D.pl)return openPl(+D.pl);\n  if(D.loc)return openLoc(D.loc);\n  if(D.lf){lfs=D.lf;lall=false;return renderLoc()}\n  if(has("lall")){lall=!lall;return renderLoc()}')
# 6) busca da home
rep('    +`<button class="btn" data-go="buscar" style="width:100%;margin-top:16px">Não achou?',
    '    +(()=>{const LL=LOC.filter(l=>LSHOW(l)&&hit(nrm([l.nome,l.bairro,l.cidade,l.categoria_principal,l.descricao,l.tipos_de_role.join(" ")].join(" "))));return LL.length?`<h3>Espaços <small>${LL.length}</small></h3><div class="list">${LL.slice(0,12).map(lItem).join("")}</div>`:""})()\n    +`<button class="btn" data-go="buscar" style="width:100%;margin-top:16px">Não achou?')
open(F, "w", encoding="utf8").write(s)
print("ok", len(s))
