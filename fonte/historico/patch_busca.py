import sys
F = sys.argv[1]
s = open(F, encoding="utf8").read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (old[:90], s.count(old))
    s = s.replace(old, new)

a = s.index("const QS=[\n"); b = s.index("const calmo=()=>ans.vibe===\"Rolê calmo\";")
s = s[:a] + r'''const QS=[
{k:"tur",q:"Quando você quer sair?",o:[["Dia","Manhã e começo da tarde","sun","#e0a000"],["Tarde","Fim de tarde e pôr do sol","sunset","#e07b00"],["Noite","Show, bar e festa","moon","#5b1670"]]},
{k:"int",q:"Que tipo de rolê?",o:[["Entretenimento","Festas, shows, festivais de música e rolês de rua","loud","#d6336c"],["História e cultura","Museus, monumentos e galerias de arte","roof","#0c8599"],["Natureza","Pedal no Utinga, Combu, parques e trilhas","calm","#1f9d55"],["Compras","Brechós, feirinhas e mercados","bag","#7048e8"],["Gastronomia","Festivais gastronômicos e feiras de comida","food","#e07b00"],["Artesanato","Aprender cerâmica, pintura, música","any","#1c7ed6"]]},
{k:"gasto",q:"Quanto você quer gastar em média?",sub:"Somamos a entrada do lugar + R$ 30 de consumo",o:[["Até R$ 30","Entrada franca + consumo","free","#1f9d55"],["Até R$ 60","","free","#1c7ed6"],["Até R$ 100","","free","#7048e8"],["Até R$ 150","","free","#5b1670"],["Tanto faz","Qualquer valor","any","#6f5876"]]},
{k:"sit",q:"Lugar pra sentar ou rolê em pé?",o:[["Lugar pra sentar","Mesa, cadeira ou banco","chair","#1c7ed6"],["Rolê em pé","Pista, roda, feira ou trilha","stand","#7048e8"]]}];
const CONSUMO=30;
const entrada=pr=>{const t=nrm(pr);if(!t)return null;if(/^(gratis|gratuit|entrada franca|entrada gratuita|free)/.test(t))return 0;const m=t.match(/r\$\s*(\d+(?:\.\d{3})*(?:,\d+)?)/);return m?parseFloat(m[1].replace(/\./g,"").replace(",",".")):null};
const custo=pr=>{const v=entrada(pr);return v==null?null:v+CONSUMO};
const brl=v=>"R$ "+(Math.round(v*100)/100).toFixed(v%1?2:0).replace(".",",");
const custoTxt=pr=>{const v=entrada(pr);return v==null?"Valor a confirmar":v===0?`~${brl(CONSUMO)} · entrada franca + consumo`:`~${brl(v+CONSUMO)} · entrada ${brl(v)} + ${brl(CONSUMO)} de consumo`};
const GMAX={"Até R$ 30":30,"Até R$ 60":60,"Até R$ 100":100,"Até R$ 150":150};
const tx2=e=>nrm([e.t,e.g,e.d,e.lugar].join(" "));
const INTE={"Entretenimento":e=>["musica","festival"].includes(e.cat)||/festa|show|baiuca|balada|\bdj\b|carimbo|pagode|samba|rock|brega|aparelhagem|bloco|karaok|stand.?up|arraia|rave|baile/.test(tx2(e)),
"História e cultura":e=>e.cat==="cultura"||/museu|monumento|galeria|exposic|historia|patrimon|acervo|teatro|cinema|visita guiada|arte/.test(tx2(e)),
"Natureza":e=>/trilha|pedal|bike|ciclis|utinga|combu|ilha|parque|natureza|corrida|caminhada|remada|praia|bosque|mangal|barco|paddle|yoga|ao ar livre/.test(tx2(e)),
"Compras":e=>e.cat==="feira"||/brecho|feirinha|bazar|vintage|garimp|loja|feira da nipo|mercado|expositor/.test(tx2(e)),
"Gastronomia":e=>e.cat==="gastro"||/gastronom|comida|food|nipo|washoku|bbq|churrasc|degusta|rodizio|culinari|acai|tacaca/.test(tx2(e)),
"Artesanato":e=>e.cat==="oficina"||/oficina|ceramica|pintura|aula|workshop|curso|miriti|bordado|croche|desenho|aprenda/.test(tx2(e))};
const PINT={"Entretenimento":p=>p.tags.includes("noite"),"História e cultura":p=>["museu","igreja","arq"].includes(p.tipo)||p.tags.includes("historia"),"Natureza":p=>["parque","ilha"].includes(p.tipo)||p.tags.includes("natureza"),"Compras":p=>p.tipo==="mercado","Gastronomia":p=>p.tags.includes("comida"),"Artesanato":p=>p.tags.includes("artesanato")};
const LINT={"Entretenimento":["Música ao vivo","Festival","Dança"],"História e cultura":["Exposição","Teatro","Cinema"],"Natureza":["Natureza","Caminhada","Ciclismo","Corrida"],"Compras":["Feira","Artesanato"],"Gastronomia":["Gastronomia"],"Artesanato":["Artesanato"]};
const turOk=e=>!ans.tur||(ans.tur==="Dia"?"Manhã":ans.tur)===e.tur;
const sitOk=e=>!ans.sit||e.sit==="a"||(ans.sit==="Rolê em pé"?"p":"s")===e.sit;
const budOk=v=>ans.gasto==null||ans.gasto==="Tanto faz"||(v!=null&&v<=GMAX[ans.gasto]);
const freeFirst=(a,c)=>((a.v===CONSUMO?0:1)-(c.v===CONSUMO?0:1))||((a.v??1e9)-(c.v??1e9));
''' + s[b:]
rep('const calmo=()=>ans.vibe==="Rolê calmo";', 'const calmo=()=>false;')
rep('const qlist=()=>QS.filter(q=>q.k==="mus"?!calmo():q.k==="calm"?calmo():true);', 'const qlist=()=>QS;')
# subtítulo da pergunta
rep('<h2>${Q.q}</h2><div class="opts${Q.o.length>3?" two":""}">', '<h2>${Q.q}</h2>${Q.sub?`<p class="date">${Q.sub}</p>`:""}<div class="opts${Q.o.length>3?" two":""}">')
# resultados
a = s.index('  const r=EV.map(e=>({e,sc:score(e)}))'); b = s.index('function renderFav(){')
s = s[:a] + r'''  const I=ans.int,cv=e=>custo(e.preco);
  const r=EV.filter(e=>(!I||INTE[I](e))&&turOk(e)&&sitOk(e)&&[...qf].every(k=>QTEST[k](e))&&(!cat||e.cat===cat)).map(e=>({e,v:cv(e)}));
  const R=r.filter(x=>budOk(x.v)).sort((a,c)=>freeFirst(a,c)||(a.e.off-c.e.off)),U=ans.gasto&&ans.gasto!=="Tanto faz"?r.filter(x=>x.v==null):[];
  const night=ans.tur==="Noite",okQ=pr=>!qf.has("gratis")||entrada(pr)===0;
  const P=cat?[]:[...PL.filter(p=>(!I||PINT[I](p))&&(!night||p.tags.includes("noite")||p.fim)&&okQ(p.preco)).map(p=>({p,v:custo(p.preco)})),
    ...LOC.filter(l=>LSHOW(l)&&l.uso==="visita"&&(!I||l.tipos_de_role.some(t=>LINT[I].includes(t)))&&(!night||l.tipos_de_role.some(t=>["Música ao vivo","Gastronomia"].includes(t)))&&(!qf.has("gratis")||l.entrada_gratuita===true)).map(l=>({l,v:l.entrada_gratuita===true?CONSUMO:null}))]
    .filter(x=>budOk(x.v)||(x.v==null&&(!ans.gasto||ans.gasto==="Tanto faz"))).sort(freeFirst);
  const cost=v=>`<span class="${v===CONSUMO?"m":""}">${v==null?"Valor a confirmar":v===CONSUMO?"Entrada franca":"~"+brl(v)+" com consumo"}</span>`;
  const evI=({e,v})=>`<button class="item sq${tz(e)}" data-open="${e.id}">${art(e,"thumb")}<span class="txt"><strong>${esc(e.t)}</strong><span class="sub">${esc(e.lugar)}${e.km!=null?" · "+String(e.km).replace(".",",")+" km":""}</span><span class="when">${esc(e.dia)}, ${esc(e.hora)} · ${esc(e.preco)}</span><span class="badges">${cost(v)}${v===CONSUMO?`<span>~${brl(CONSUMO)} com consumo</span>`:""}${e.acess?"<span>Acessível</span>":""}${e.fechado?"<span>Fechado</span>":""}</span></span>${heart(e)}</button>`;
  const plI=x=>x.p?`<button class="item tour" data-pl="${x.p.id}">${plArt(x.p,"thumb")}<span class="txt"><strong>${esc(x.p.n)}</strong><span class="sub">${esc(x.p.b)} · ${esc(TIPO[x.p.tipo])}</span><span class="when">${esc(x.p.h)}</span><span class="badges">${cost(x.v)}${x.v===CONSUMO?`<span>~${brl(CONSUMO)} com consumo</span>`:""}</span></span></button>`:lItem(x.l);
  const got=QS.map(q=>ans[q.k]).filter(Boolean);
  b.innerHTML=`<h2>Rolês pra você</h2><div class="ans">${got.length?got.map(a=>`<span>${esc(a)}</span>`).join(""):"<span>Sem preferências</span>"}</div><button class="redo" data-redo>Refazer perguntas</button><p class="note" style="margin:10px 0 0">Valor médio = entrada + ${brl(CONSUMO)} de consumo. Entrada franca aparece primeiro.</p><h3>Filtro rápido</h3><div class="chips">${QF.map(([k,l,i])=>`<button class="chip${qf.has(k)?" on":""}" data-qf="${k}">${IC[i]}${l}</button>`).join("")}</div><h3>Categoria</h3><div class="chips">${catChips("cat")}</div>
  <h3>${R.length} ${R.length===1?"rolê com data":"rolês com data"}</h3><div class="list">${R.length?R.map(evI).join(""):`<div class="empty"><b>Nenhum rolê na agenda com essas respostas</b>Tente outro horário, valor ou tire um filtro.${qf.size?`<br><br><button class="btn" data-clearqf>Limpar filtro rápido</button>`:""}</div>`}</div>
  ${P.length?`<h3>Lugares pra ir <small>${P.length}</small></h3><div class="list">${P.slice(0,12).map(plI).join("")}</div>`:""}
  ${U.length?`<h3>Valor a confirmar <small>${U.length}</small></h3><p class="note" style="margin:-4px 0 10px">Combinam com você, mas o preço ainda não foi divulgado.</p><div class="list">${U.slice(0,8).map(evI).join("")}</div>`:""}`;
}
''' + s[b:]
open(F, "w", encoding="utf8").write(s)
print("ok")
