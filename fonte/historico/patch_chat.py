import sys
F=sys.argv[1];s=open(F,encoding='utf8').read()
def rep(a,b):
  global s;assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
# default chats -> invites only
a=s.index('const DEF={fav:[2,7,12,15],profile:null,rev:{},checkins:{},unread:{bia:1,grupo:3},chats:{');b=s.index('let ST=JSON.parse(JSON.stringify(DEF));')
s=s[:a]+'''const DEF={fav:[2,7,12,15],profile:null,rev:{},checkins:{},chatv:3,unread:{bia:1,grupo:1},chats:{
bia:[{f:"bia",evi:0,st:"pend",h:"17:02"}],
rafa:[{f:"me",evi:3,st:"ok",h:"ontem"}],
ju:[{f:"ju",evi:6,st:"pend",h:"seg"}],
grupo:[{f:"rafa",evi:2,st:"pend",h:"10:15",resp:{bia:"ok",ju:"ok"}}]}};
'''+s[b:]
rep('ST.checkins=ST.checkins||{};ST.turista=false;','ST.checkins=ST.checkins||{};ST.turista=false;\nif(ST.chatv!==3){ST.chats=JSON.parse(JSON.stringify(DEF.chats));ST.unread=Object.assign({},DEF.unread);ST.chatv=3}')
# rendering
a=s.index('const lastLine=k=>');b=s.index('function openChat(k){')
s=s[:a]+r'''const evOf=m=>m.ev!=null?byId(m.ev):(EV.length?EV[m.evi%EV.length]:SAMPLE[0]);
const fixEv=m=>{if(m.ev==null){const e=evOf(m);if(e)m.ev=e.id}};
const lastLine=k=>{const m=ST.chats[k].at(-1);if(!m)return"";const e=evOf(m),w=m.f==="me"?"Você: ":first(m.f)+": ";if(!e)return"";
  if(m.rem)return (m.f==="me"?"Você enviou um lembrete":first(m.f)+" enviou um lembrete")+(m.st==="ok"?" ✓":"");
  return m.st==="ok"?(m.f==="me"?(k==="grupo"?"Convite aceito 👍":first(k)+" aceitou 👍"):"Você aceitou 👍"):m.st==="no"?(m.f==="me"?first(k)+" recusou 👎":"Você recusou 👎"):w+"convite pra "+e.t};
function renderConv(){
  $("friends").innerHTML=Object.keys(FR).map(k=>`<button data-chat="${k}">${av(k)}${esc(FR[k].n.split(" ")[0])}</button>`).join("");
  const ks=Object.keys(FR).sort((a,b)=>(ST.unread[b]||0)-(ST.unread[a]||0));
  $("convs").innerHTML=ks.map(k=>`<button class="conv" data-chat="${k}">${av(k)}<span class="txt"><strong>${esc(FR[k].n)}</strong><span class="sub">${esc(lastLine(k))}</span></span><time>${esc(ST.chats[k].at(-1)?.h||"")}${ST.unread[k]?`<i>${ST.unread[k]}</i>`:""}</time></button>`).join("");
  const u=Object.values(ST.unread).reduce((a,b)=>a+b,0);$("nbadge").hidden=!u;$("nbadge").textContent=u;
}
const evCard=(e,lab)=>`<button class="evmsg" data-open="${e.id}">${art(e,"thumb")}<span><b>${esc(e.t)}</b><span class="sub" style="color:inherit;opacity:.8;font-size:12px">${esc(e.dia)}, ${esc(e.hora)} · ${esc(e.lugar)}</span><em>${lab||"Ver rolê"}</em></span></button>`;
const remInfo=e=>`<dl class="remdl"><dt>Rolê</dt><dd>${esc(e.t)}</dd><dt>Local</dt><dd>${esc([e.lugar,e.bairro].filter(Boolean).join(", "))}</dd><dt>Data</dt><dd>${esc(e.dia)}, ${esc(e.hora)}</dd><dt>Valor</dt><dd>${esc(e.preco)}</dd></dl>`;
function renderChat(){
  const c=$("chat");if(!chatId){c.hidden=true;return}
  const k=chatId,F=FR[k],G=k==="grupo";
  const body=ST.chats[k].map((m,i)=>{const me=m.f==="me",e=evOf(m);if(!e)return"";const who=G&&!me?`<small class="who">${esc(first(m.f))}</small>`:"";
    if(m.rem){const head=me?`Você criou um lembrete no celular de ${esc(G?"todos":first(k))}`:`${esc(first(m.f))} quer criar um lembrete no seu celular`;
      const act=me?(m.st==="ok"?`<p class="rst ok">Lembrete aceito ✓</p>`:`<p class="rst">Aguardando ${esc(G?"a galera":first(k))} aceitar…</p>`)
        :m.st==="ok"?`<p class="rst ok">Lembrete salvo ✓</p><div class="remacts"><button class="rbtn" data-ics="${e.id}">${IC.cal||"📅"} Agenda do celular</button><a class="rbtn" href="${gcalUrl(e)}" target="_blank" rel="noopener">Google Agenda</a></div>`
        :m.st==="no"?`<p class="rst">Lembrete recusado</p>`:`<div class="remacts"><button class="rbtn yes" data-remok="${i}">⏰ Aceitar lembrete</button><button class="rbtn" data-remno="${i}">Agora não</button></div>`;
      return `<div class="bub rem ${me?"me":"them"}">${who}<span class="remh">⏰ ${head}</span>${remInfo(e)}${act}<small>${esc(m.h)}</small></div>`}
    let st="";
    if(me){if(G){const R=m.resp||{};st=`<p class="rst">${["bia","rafa","ju"].map(f=>`${esc(first(f))} ${R[f]==="ok"?"👍":R[f]==="no"?"👎":"…"}`).join(" · ")}</p>`;if(Object.values(R).includes("ok")&&!m.remSent)st+=`<button class="rbtn yes" data-remsend="${i}">⏰ Criar lembrete no celular de quem aceitou</button>`}
      else st=m.st==="ok"?`<p class="rst ok">${esc(first(k))} aceitou 👍</p>${m.remSent?"":`<button class="rbtn yes" data-remsend="${i}">⏰ Criar lembrete no celular de ${esc(first(k))}</button>`}`:m.st==="no"?`<p class="rst">${esc(first(k))} recusou 👎</p>`:`<p class="rst">Aguardando resposta…</p>`}
    else st=m.st==="ok"?`<p class="rst ok">Você aceitou 👍</p>`:m.st==="no"?`<p class="rst">Você recusou 👎</p>`:`<div class="likes"><button class="lk yes" data-invok="${i}" aria-label="Aceitar convite">👍<span>Aceito</span></button><button class="lk no" data-invno="${i}" aria-label="Recusar convite">👎<span>Recuso</span></button></div>`;
    return `<div class="bub inv ${me?"me":"them"}">${who}<span class="remh">${me?"Você convidou pra esse rolê":"Bora nesse rolê?"}</span>${evCard(e)}${st}<small>${esc(m.h)}</small></div>`}).join("");
  c.innerHTML=`<div class="chead"><button class="back" data-closechat aria-label="Voltar">←</button>${av(k)}<span><strong>${esc(F.n)}</strong><span class="sub">${esc(F.g||"Convites de rolê")}</span></span></div><div class="msgs" id="msgs">${body}${typing===k?`<span class="typing">${G?"A galera":esc(first(k))} está respondendo…</span>`:""}</div><div class="composer"><button type="button" class="btn main invbtn" data-pick>${IC.pin} Convidar pra um rolê</button></div>`;
  c.hidden=false;const ms=$("msgs");ms.scrollTop=ms.scrollHeight;
}
const bump=k=>{if(chatId!==k)ST.unread[k]=(ST.unread[k]||0)+1;save();renderConv();if(chatId===k)renderChat()};
function sendMsg(k,m){
  const msg=Object.assign({f:"me",h:now(),st:"pend"},m);if(k==="grupo")msg.resp={};ST.chats[k].push(msg);save();
  typing=k;renderConv();if(chatId===k)renderChat();
  setTimeout(()=>{typing=null;if(k==="grupo"){["bia","rafa","ju"].forEach(f=>msg.resp[f]=Math.random()<.75?"ok":"no");msg.st=Object.values(msg.resp).includes("ok")?"ok":"no"}else msg.st=Math.random()<.8?"ok":"no";bump(k)},1500);
}
function invAnswer(i,ok){const k=chatId,m=ST.chats[k][i];fixEv(m);m.st=ok?"ok":"no";save();renderChat();renderConv();
  if(ok){typing=k;renderChat();setTimeout(()=>{typing=null;ST.chats[k].push({f:m.f,ev:m.ev,rem:1,st:"pend",h:now()});bump(k)},1300)}}
function remSend(i){const k=chatId,m=ST.chats[k][i];fixEv(m);m.remSent=1;const r={f:"me",ev:m.ev,rem:1,st:"pend",h:now()};ST.chats[k].push(r);save();renderChat();renderConv();
  setTimeout(()=>{r.st="ok";bump(k)},1500)}
/* lembrete: arquivo de agenda (.ics) e link do Google Agenda */
const evDate=e=>e.data&&/^\d{4}-\d{2}-\d{2}$/.test(e.data)?e.data:(d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`)(dayDate(e.off||0));
const evHM=e=>{const m=String(e.hora||"").match(/(\d{1,2})\s*h\s*(\d{2})?/i);return m?[+m[1],+(m[2]||0)]:null};
function evSpan(e){const d=evDate(e).replace(/-/g,""),hm=evHM(e);if(!hm){const n=new Date(evDate(e)+"T12:00:00");n.setDate(n.getDate()+1);const d2=`${n.getFullYear()}${String(n.getMonth()+1).padStart(2,"0")}${String(n.getDate()).padStart(2,"0")}`;return {allDay:true,a:d,b:d2}}
  const p=v=>String(v).padStart(2,"0"),st=new Date(`${evDate(e)}T${p(hm[0])}:${p(hm[1])}:00`),en=new Date(st.getTime()+3*36e5),f=x=>`${x.getFullYear()}${p(x.getMonth()+1)}${p(x.getDate())}T${p(x.getHours())}${p(x.getMinutes())}00`;return {allDay:false,a:f(st),b:f(en)}}
const evDesc=e=>[e.d,"Valor: "+e.preco,e.hora&&!evHM(e)?"Horário: "+e.hora:"",e.fonte?"Mais info: "+e.fonte:"","Convite pelo Rolêzinhos"].filter(Boolean).join("\n");
const evLoc=e=>[e.lugar,e.bairro,"Belém - PA"].filter(Boolean).join(", ");
const gcalUrl=e=>{const S=evSpan(e);return "https://calendar.google.com/calendar/render?action=TEMPLATE&text="+encodeURIComponent(e.t)+"&dates="+S.a+"/"+S.b+"&details="+encodeURIComponent(evDesc(e))+"&location="+encodeURIComponent(evLoc(e))+(S.allDay?"":"&ctz=America/Belem")};
function icsOf(e){const S=evSpan(e),x=t=>String(t).replace(/\\/g,"\\\\").replace(/;/g,"\;").replace(/,/g,"\\,").replace(/\n/g,"\\n"),st=new Date().toISOString().replace(/[-:]/g,"").replace(/\.\d+/,"");
  return ["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Rolezinhos//PT-BR","CALSCALE:GREGORIAN","METHOD:PUBLISH","BEGIN:VEVENT","UID:role-"+e.id+"@rolezinhos","DTSTAMP:"+st,S.allDay?"DTSTART;VALUE=DATE:"+S.a:"DTSTART;TZID=America/Belem:"+S.a,S.allDay?"DTEND;VALUE=DATE:"+S.b:"DTEND;TZID=America/Belem:"+S.b,"SUMMARY:"+x(e.t),"LOCATION:"+x(evLoc(e)),"DESCRIPTION:"+x(evDesc(e)),"BEGIN:VALARM","ACTION:DISPLAY","DESCRIPTION:"+x(e.t),"TRIGGER:-PT2H","END:VALARM","END:VEVENT","END:VCALENDAR"].join("\r\n")}
async function saveIcs(e){const data=icsOf(e),name=("role-"+nrm(e.t).replace(/[^a-z0-9]+/g,"-").slice(0,40)+".ics").replace(/-+\.ics$/,".ics");
  try{const d=await window.claude?.use?.("downloads");if(d){await d.save({filename:name,data:new Blob([data],{type:"text/calendar"})});toast("Lembrete salvo. Abra o arquivo pra adicionar à agenda.");return}}catch(err){if(err&&/declin|cancel|dismiss/i.test(String(err.code||err.message)))return}
  const u=URL.createObjectURL(new Blob([data],{type:"text/calendar;charset=utf-8"})),a=document.createElement("a");a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);toast("Abrindo na agenda do celular…")}
'''+s[b:]
# CSS
rep('.composer input{border-radius:22px;padding:10px 14px}','''.composer input{border-radius:22px;padding:10px 14px}
.invbtn{flex:1;display:flex;align-items:center;justify-content:center;gap:8px}.invbtn svg{width:20px;height:20px}
.bub.inv,.bub.rem{max-width:88%}.remh{display:block;font-size:13px;font-weight:600;opacity:.9}
.rst{margin:8px 0 0;font-size:13px;font-weight:600;opacity:.85}.rst.ok{opacity:1}
.likes{display:flex;gap:8px;margin-top:10px}.lk{flex:1;display:flex;align-items:center;justify-content:center;gap:6px;border-radius:14px;padding:10px;font-size:20px;background:var(--card);border:2px solid var(--line)}.lk span{font-size:14px;font-weight:700}.lk.yes{border-color:#1f9d55;color:#1f9d55}.lk.no{border-color:#e03131;color:#e03131}
.rbtn{display:inline-flex;align-items:center;justify-content:center;gap:6px;border-radius:12px;padding:9px 12px;margin-top:8px;font-size:13.5px;font-weight:700;background:var(--card);color:var(--hi);border:2px solid var(--line);text-decoration:none}.rbtn.yes{background:#176ff2;border-color:#176ff2;color:#fff}.me .rbtn{background:#fff;color:#176ff2;border-color:#fff}
.remacts{display:flex;flex-wrap:wrap;gap:8px}.remacts .rbtn{flex:1}
.remdl{display:grid;grid-template-columns:auto 1fr;gap:3px 10px;margin:8px 0 0;font-size:13px;background:#ffffff1f;border-radius:12px;padding:8px 10px}.them .remdl{background:var(--soft)}.remdl dt{font-weight:700;opacity:.8}.remdl dd{margin:0;overflow-wrap:anywhere}''')
# share sheet: no message field
rep('<div class="field"><label for="shmsg">Mensagem (opcional)</label><input id="shmsg" maxlength="120" placeholder="Bora nesse?"></div>','')
rep('<h4>Compartilhar com amigo</h4>','<h4>Convidar pra esse rolê</h4>')
rep('if(D.sendto){const k=D.sendto,txt=$("shmsg").value.trim();sendMsg(k,txt?{ev:cur,t:txt}:{ev:cur});','if(D.sendto){const k=D.sendto;sendMsg(k,{ev:cur});')
rep('<h4>Indicar um rolê</h4><p class="sub">Para ${esc(FR[chatId].n)}</p>','<h4>Convidar pra um rolê</h4><p class="sub">Para ${esc(FR[chatId].n)}</p>')
rep('<em>Indicar</em></button>`).join("")}<button class="btn" data-close','<em>Convidar</em></button>`).join("")}<button class="btn" data-close')
# handlers
rep('  if(has("pick"))return picker("ev");','''  if(has("pick"))return picker("ev");
  if(D.invok!==undefined)return invAnswer(+D.invok,true);
  if(D.invno!==undefined)return invAnswer(+D.invno,false);
  if(D.remsend!==undefined)return remSend(+D.remsend);
  if(D.remok!==undefined){const m=ST.chats[chatId][+D.remok];m.st="ok";save();renderChat();renderConv();const e=evOf(m);if(e)saveIcs(e);return}
  if(D.remno!==undefined){ST.chats[chatId][+D.remno].st="no";save();renderChat();renderConv();return}
  if(D.ics){const e=byId(+D.ics);if(e)saveIcs(e);return}''')
rep('const KEYS=["glogin",','const KEYS=["invok","invno","remsend","remok","remno","ics","glogin",')
# old composer submit no longer exists; keep harmless
open(F,'w',encoding='utf8').write(s);print('ok')
