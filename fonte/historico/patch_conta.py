import json,sys
F=sys.argv[1];s=open(F,encoding='utf8').read()
def rep(a,b):
  global s;assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)
d=json.load(open('/private/tmp/claude-501/bairros/bairros.json'))
B=sorted(set(d['Belém']+['Antônio Lemos']),key=lambda x:x.lower());A=sorted(d['Ananindeua'],key=lambda x:x.lower())
BAI=json.dumps({"Belém":B,"Ananindeua":A},ensure_ascii=False)
# CSS
rep('.field label{font-size:14px;font-weight:700}','''.field label{font-size:14px;font-weight:700}
.field select{font:16px Montserrat;color:var(--ink);background:var(--card);border:2px solid var(--line);border-radius:12px;padding:11px 12px;width:100%;outline:0;appearance:none;-webkit-appearance:none;background-image:linear-gradient(45deg,transparent 50%,currentColor 50%),linear-gradient(135deg,currentColor 50%,transparent 50%);background-position:calc(100% - 18px) 50%,calc(100% - 12px) 50%;background-size:6px 6px;background-repeat:no-repeat}
.field select:focus{border-color:var(--hi)}
.frow{display:grid;grid-template-columns:1fr 1fr;gap:10px}.frow .field{margin-top:12px}
.atin{display:flex;align-items:center;border:2px solid var(--line);border-radius:12px;background:var(--card);padding-left:12px}.atin:focus-within{border-color:var(--hi)}.atin b{color:var(--mute);font-size:16px}.atin input{border:0!important;padding-left:2px!important}
.field .hint{font-size:12px;color:var(--mute)}
.gsign{width:100%;display:flex;align-items:center;justify-content:center;gap:10px;margin-top:18px;background:#fff;border:2px solid var(--line);color:var(--ink)}.gsign svg{width:20px;height:20px}
.ordiv{display:flex;align-items:center;gap:10px;color:var(--mute);font-size:13px;margin:18px 0 2px}.ordiv::before,.ordiv::after{content:"";flex:1;height:1px;background:var(--line)}
.authsw{display:block;margin:16px auto 0;background:none;border:0;color:var(--hi);font-weight:700;font-size:14px}''')
# form
a=s.index('    const v=P||{nome:"Luan",user:"luan",bairro:"",bio:""};');b=s.index('    return;\n  }\n  const mine=')
s=s[:a]+r'''    b.innerHTML=contaForm(P);
'''+s[b:]
JS=r'''const BAIRROS=__BAI__;
const FB_CONFIG=null; // cole aqui o firebaseConfig do seu projeto Firebase para ativar o login (Google + email e senha)
let FBA=null,authMode="criar",GPRE=null;
const fbOn=()=>!!FB_CONFIG&&/^https?:$/.test(location.protocol)&&!/claude\.ai$|claudeusercontent\.com$/.test(location.hostname);
async function fbAuth(){if(!fbOn())return null;if(FBA)return FBA;const V="10.12.2";const [{initializeApp},A]=await Promise.all([import(`https://www.gstatic.com/firebasejs/${V}/firebase-app.js`),import(`https://www.gstatic.com/firebasejs/${V}/firebase-auth.js`)]);FBA={a:A.getAuth(initializeApp(FB_CONFIG)),A};return FBA}
const GICON='<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>';
const bairroOpts=(cid,bai)=>`<option value="">Escolha seu bairro</option>`+Object.entries(BAIRROS).map(([c,L])=>`<optgroup label="${c}">${L.map(n=>`<option value="${esc(c+"|"+n)}"${c===cid&&n===bai?" selected":""}>${esc(n)}</option>`).join("")}</optgroup>`).join("");
function contaForm(P){
  if(!P&&authMode==="entrar")return `<h2>Entrar</h2><p class="date">Use o email e a senha da sua conta</p><button type="button" class="btn gsign" data-glogin>${GICON}Entrar com Google</button><div class="ordiv">ou</div><form id="pl"><div class="field"><label for="pl-email">Email</label><input id="pl-email" type="email" required autocomplete="email"></div><div class="field"><label for="pl-senha">Senha</label><input id="pl-senha" type="password" required minlength="6" autocomplete="current-password"></div><div class="acts" style="margin-top:18px"><button class="btn main" style="flex:1">Entrar</button></div></form><button class="authsw" data-authmode="criar">Não tem conta? Criar perfil</button>`;
  const v=P||GPRE||{},g=!!(v.via==="google"),sobre=v.sobrenome||"",nome=P&&!P.sobrenome?(P.nome||""):(v.nome1||v.nome||"");
  return `<h2>${P?"Editar perfil":"Crie seu perfil"}</h2><p class="date">${P?"Atualize seus dados":"Avalie os lugares que você foi e converse com os amigos"}</p>${P||g?"":`<button type="button" class="btn gsign" data-glogin>${GICON}Continuar com Google</button><div class="ordiv">ou crie com email</div>`}${g&&!P?`<p class="note" style="margin-top:12px">Conectado com Google. Falta escolher seu usuário e bairro.</p>`:""}
  <form id="pf"><div class="frow"><div class="field"><label for="pf-nome">Nome</label><input id="pf-nome" required maxlength="30" autocomplete="given-name" value="${esc(nome)}"></div><div class="field"><label for="pf-sobre">Sobrenome</label><input id="pf-sobre" required maxlength="40" autocomplete="family-name" value="${esc(sobre)}"></div></div>
  <div class="field"><label for="pf-user">Usuário</label><div class="atin"><b>@</b><input id="pf-user" required minlength="3" maxlength="24" pattern="[a-z0-9._]{3,24}" autocapitalize="none" autocomplete="username" spellcheck="false" value="${esc(v.user||"")}" placeholder="seuusuario"></div><span class="hint">Letras minúsculas, números, ponto e _</span></div>
  <div class="field"><label for="pf-bairro">Bairro</label><select id="pf-bairro" required>${bairroOpts(v.cidade||"Belém",v.bairro||"")}</select></div>
  <div class="field"><label for="pf-email">Email</label><input id="pf-email" type="email" required maxlength="80" autocomplete="email" value="${esc(v.email||"")}"${g||P&&P.uid?" readonly":""}></div>
  ${P||g?"":`<div class="field"><label for="pf-senha">Senha</label><input id="pf-senha" type="password" required minlength="6" maxlength="64" autocomplete="new-password"><span class="hint">Mínimo de 6 caracteres</span></div>`}
  <div class="acts" style="margin-top:18px"><button class="btn main">${P?"Salvar":"Criar perfil"}</button>${P?`<button type="button" class="btn" data-canceledit>Cancelar</button>`:""}</div></form>
  ${P?"":`<button class="authsw" data-authmode="entrar">Já tenho conta · Entrar</button>`}${fbOn()?"":`<p class="note" style="margin-top:14px">Por enquanto o perfil fica salvo só neste aparelho e a senha não é guardada. O login com Google e senha liga quando a conta do app for conectada.</p>`}`}
const AERR={"auth/email-already-in-use":"Esse email já tem conta. Toque em Entrar.","auth/invalid-email":"Email inválido.","auth/weak-password":"Senha fraca: use pelo menos 6 caracteres.","auth/invalid-credential":"Email ou senha incorretos.","auth/wrong-password":"Email ou senha incorretos.","auth/user-not-found":"Não achamos conta com esse email.","auth/popup-closed-by-user":"Login com Google cancelado.","auth/too-many-requests":"Muitas tentativas. Espere um pouco."};
const aerr=e=>toast(AERR[e&&e.code]||"Não deu pra entrar agora. Tente de novo.");
async function googleLogin(){const F=await fbAuth().catch(()=>null);if(!F){toast("O login com Google ainda não está ativado neste app.");return}
  try{const r=await F.A.signInWithPopup(F.a,new F.A.GoogleAuthProvider()),u=r.user,parts=(u.displayName||"").trim().split(/\s+/);
    if(ST.profile&&ST.profile.uid===u.uid){renderPerfil();return}
    GPRE={via:"google",uid:u.uid,email:u.email||"",nome1:parts[0]||"",sobrenome:parts.slice(1).join(" ")};authMode="criar";renderPerfil()}catch(e){aerr(e)}}
async function saveConta(){const g=id=>$(id)?$(id).value.trim():"",P=ST.profile,user=g("pf-user").replace(/^@/,"").toLowerCase(),[cid,bai]=(g("pf-bairro")||"|").split("|");
  if(!/^[a-z0-9._]{3,24}$/.test(user)){toast("Usuário: 3 a 24 letras minúsculas, números, ponto ou _");$("pf-user").focus();return}
  if(!bai){toast("Escolha seu bairro");$("pf-bairro").focus();return}
  const base={nome:(g("pf-nome")+" "+g("pf-sobre")).trim(),nome1:g("pf-nome"),sobrenome:g("pf-sobre"),user,bairro:bai,cidade:cid,email:g("pf-email")};
  let uid=P&&P.uid||GPRE&&GPRE.uid||null,via=P&&P.via||GPRE&&GPRE.via||"email";
  if(!P&&!GPRE){const F=await fbAuth().catch(()=>null);if(F){try{const r=await F.A.createUserWithEmailAndPassword(F.a,base.email,g("pf-senha"));uid=r.user.uid;await F.A.updateProfile(r.user,{displayName:base.nome}).catch(()=>{})}catch(e){aerr(e);return}}}
  ST.profile={...base,uid,via};GPRE=null;editing=false;save();syncPerfil();renderPerfil();renderConv();top0();toast(P?"Perfil salvo":"Perfil criado")}
async function loginEmail(){const F=await fbAuth().catch(()=>null);if(!F){toast("O login ainda não está ativado neste app. Crie o perfil neste aparelho.");return}
  try{const r=await F.A.signInWithEmailAndPassword(F.a,$("pl-email").value.trim(),$("pl-senha").value);const u=r.user,parts=(u.displayName||"").split(/\s+/);
    if(!(ST.profile&&ST.profile.uid===u.uid)){GPRE={via:"email",uid:u.uid,email:u.email||"",nome1:parts[0]||"",sobrenome:parts.slice(1).join(" ")}}authMode="criar";renderPerfil()}catch(e){aerr(e)}}
'''.replace('__BAI__',BAI.replace('<','\\u003c'))
rep('function renderPerfil(){',JS+'function renderPerfil(){')
rep('''  if(ev.target.id==="pf"){const g=id=>$(id).value.trim();ST.profile={nome:g("pf-nome")||"Luan",user:g("pf-user").replace(/^@/,"")||"luan",bairro:g("pf-bairro"),bio:g("pf-bio")};editing=false;save();syncPerfil();renderPerfil();renderConv();top0();toast("Perfil salvo");}''',
'''  if(ev.target.id==="pf"){saveConta()}
  if(ev.target.id==="pl"){loginEmail()}''')
rep('  if(has("canceledit")){editing=false;return renderPerfil()}','  if(has("canceledit")){editing=false;return renderPerfil()}\n  if(has("glogin"))return googleLogin();\n  if(D.authmode){authMode=D.authmode;return renderPerfil()}')
open(F,'w',encoding='utf8').write(s);print('ok')
