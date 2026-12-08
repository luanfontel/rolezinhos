# Rolêzinhos: notas para o Claude

App de rolês, eventos e lugares de Belém e região. Um único HTML, sem framework.

## Onde está cada coisa
- `fonte/roles-em-belem.html`: **o código do app. Edite só este arquivo.**
- `fonte/eventos.json`: agenda real (eventos coletados de perfis públicos).
- `fonte/locais.json`: base de locais.
- `fonte/fontes.json` (e a tabela `fonte/fontes.md`): 53 fontes a monitorar por município (prefeituras, secretarias, imprensa, instituições), com categorias, status e links testados em 03/12/2026. Instagram só o que o dono informou; o resto fica `null`, nunca presumido.
- `fonte/build.py`: gera `index.html`, `agenda.json` e `locais.json` na raiz.
- `img/` (fotos de lugares, logo `img/logo-h.webp`) e `ev/` (flyers): ficam na raiz e são usados pelos dois destinos.
- `fonte/historico/`: scripts de alterações antigas, só para consulta.
- **Não edite `index.html` à mão:** é gerado pelo build.

## Fluxo de trabalho
1. Edite `fonte/roles-em-belem.html`.
2. Rode `python3 fonte/build.py` na raiz do repositório.
3. Teste localmente com `python3 -m http.server 8798` e abra http://localhost:8798/?v=N. Mude o `v` para furar o cache.
4. Commit e push na `main`. O GitHub Pages publica em https://luanfontel.github.io/rolezinhos/ em ~1 min.
5. (Opcional) Atualize o artifact do claude.ai, slug `f2b1261f-1048-4ee2-9d00-de36997dd17a`:
   - Use `publish_files` em modo patch: `fonte/roles-em-belem.html` como `index.html`, mais as imagens alteradas em `img/...`.
   - Lá o app lê eventos e perfis do `db` do artifact. No GitHub Pages ele lê `agenda.json`.

## PWA (site instalável)
- `manifest.webmanifest` e `icons/` ficam na raiz. `fonte/sw.js` é o modelo do service worker: o build gera `sw.js` na raiz com um hash novo, o que renova o cache a cada publicação.
- O `build.py` injeta no `index.html` as tags do manifesto, o registro do service worker e o convite "Instalar". Isso não vai pro artifact do claude.ai.
- Agenda e páginas: rede primeiro, cache como reserva offline. Imagens: cache primeiro. Login e Firestore (outros domínios) nunca passam pelo cache.

## Cidades
- Cobertura: Belém, Mosqueiro, Ananindeua, Marituba, Benevides (inclui o distrito do Murinin), Santa Bárbara do Pará, Santa Izabel do Pará, Castanhal, Bragança e Salinópolis.
- Regra do dono (03/12/2026): locais do Google Maps (loc111 em diante) só aparecem no app quando têm `instagram_url`. O `build.py` filtra isso na linha embutida; `locais.json` guarda todos. Lista dos sem perfil: `fonte/instagram-pendentes.txt`. Lista em `CIDADES` (código) e campo `cidade` de cada local.
- O app pede a localização na primeira abertura (ou a pessoa escolhe a cidade) e filtra eventos e locais. Fica em `ST.cidade`/`ST.geo`, só no aparelho. O evento herda a cidade do local de mesmo nome; sem local cadastrado vale Belém.
- Os locais embutidos no app vêm de `locais.json` (o build regenera a linha `const LOC=`). Locais de balneário/praia sem coordenadas: dados de matérias, marcados como não verificados.

## Mapa "Buscar rolês próximos de mim"
- Aba **Mapa** na barra (celular: entre Início e Buscar rolê; computador: menu de cima) abre o mapa como aba (`#mapov.tab`, `go("mapa")`), sem cobrir a barra; trocar de aba fecha o mapa e a localização. No celular o Buscar rolê fica no centro da barra: 2 abas de cada lado (Início, Mapa | Buscar | Explorar, Perfil).
- O botão no Meu perfil também abre a aba Mapa (Leaflet + OpenStreetMap, carregados da CDN só ao abrir) com `watchPosition`; a posição nunca é salva nem enviada. Código em `roles-em-belem.html` (bloco `MAPBTN`/`evCoord`/`mapaDraw`).
- Coordenada do evento: `GEOV` (lugares sem cadastro, do OpenStreetMap), depois `PL` e `LOC` com latitude. Sem coordenada o evento fica só na agenda: não invente, confira no mapa antes de adicionar. Coordenadas novas de locais vêm do Nominatim (06/12/2026) e ficam em `fonte_de_dados`.

## Detalhes do código
- **Estado:** fica no localStorage `roles-v2` (objeto `ST`, padrões em `DEF`).
- **Funções úteis:**
  - Texto e preço: `nrm()` normaliza texto; `esc()` escapa HTML; `entrada(preco)` lê o valor da entrada; `CONSUMO=30`.
  - Busca: `parseQ` e `nearEv` (se não tiver hoje, mostra os próximos dias); `byDay` agrupa por Hoje/Amanhã/...
  - Explorar: faixas de preço em `TIERS` ($ verde até 💎 Exclusivo).
  - Sem filtro de valor (pedido do dono, 07/12/2026): nenhuma pergunta "quanto quer gastar" na busca nem no "Explore a cidade", e sem o filtro rápido "Entrada grátis". Toda lista ordena do mais barato pro mais caro (`freeFirst`, dentro de cada dia); "Valor a confirmar" fica no fim.
  - Buscar rolê: escolhendo Vibes (antes "Entretenimento", trocado pelo dono em 07/12/2026), a pergunta seguinte é o gênero musical (`k:"gen"`, `so:"Vibes"`; `qlist()` só mostra a pergunta nesse caso). O gênero sai do texto do evento pelas regex em `GEN` (`genOk`); sem resultado, cai pros outros rolês de Vibes.
  - Buscar rolê, visual (07/12/2026): perguntas e opções centralizadas. A resposta de "Quando você quer sair?" troca o tema do site inteiro (`tema()` põe `tema-manha`/`tema-tarde`/`tema-noite` no `<html>`): manhã clara com sol, tarde em tons quentes com sol grande, noite escura com estrelas e lua. O céu é a camada `#ceu` (só CSS, sem imagem). Ao tocar numa opção ela se enche com a cor da opção (`.pick`, ~0,4 s) e só então avança; `pickT` cancela o avanço se a tela redesenhar.
  - Tema (07/12/2026, pedido do dono): o site é **sempre de noite** por padrão (sem classe no `<html>`). Escolher Dia no Buscar rolê põe `tema-manha`: o site clareia devagar (~2,6 s, classe temporária `mudando`) e o sol sobe do pé da tela (`#ceu .c-sol`). Tarde põe `tema-tarde`. "Refazer perguntas" volta pra noite. O `build.py` pinta o primeiro quadro em azul-noite.
  - Botão Buscar rolê: lupa dourada brilhando com estrelinhas (`.brilhos`) e halo; ao clicar abre um portal flat (`portal()`, círculos que crescem a partir do botão) e só então troca de tela.
  - Modo viagem = tema amazônico (07/12/2026, inspirado numa camisa que o dono mandou; nada da marca ou das fotos foi usado): classe `viagem` no `<html>`, verde-mata, vermelho-guaraná, dourado e creme. Fundo em `#ceu .v-*`: padrão de olhos de guaraná andando, cascatas de olhos nas laterais e olhos que olham em volta e piscam. No menu entra uma faixa em zigue-zague animada. Os SVGs ficam em data URI no CSS; codifique o `#` das cores como `%23`.
  - Botão Buscar rolê: alterna a lupa sozinha e o texto "Buscar rolê" em loop de 6 s (`.sl-lupa`/`.sl-txt`), com sol suave e lua orbitando (`.orbita`).
  - Treinar e História e cultura pulam a pergunta "Lugar pra sentar" (`nao:[...]` no `QS`, filtrado em `qlist()`).
  - Matinta Pereira (lenda de Belém): `#matinta` passeia pela tela 7 s depois de abrir e a cada 55 s. Para em rolês e botões visíveis e às vezes se assusta ("Égua!", "Vixe!"). Não aparece com folha, mapa ou chat abertos nem com animações desligadas no aparelho.
  - O botão Buscar rolê é o **sol** amarelo (o site é de noite); a lua gira na órbita dele. Rolando a página mais de ~1,4 tela, a classe `fundo` mostra uma lua grande orbitando o site (`#ceu .c-luaorb`).
  - Noite como rio (pedido do dono): ondas (`#ceu .c-rio`), boto-cor-de-rosa pulando (`.c-boto`) e Iara numa pedra (`.c-iara`). O Arrastão do Pavulagem (`#arrastao`, boi azul na frente e brincantes atrás) passa a cada 80 s, só de noite. **Regra do dono: ilustrações animadas ficam sempre no plano de fundo, atrás do conteúdo** (Matinta e Arrastão com `z-index:0`).
  - **Cenas da noite** (07/12/2026): um personagem por vez, com o cenário inteiro trocando devagar (classe `cena-*` no `<html>`, camadas `#ceu .cs-*`). O diretor no fim do script segue a ordem: Iara na água → Curupira na floresta → boto pulando na água → bar paraense onde o boto vira homem de chapéu branco (`.bh`) → Arrastão na rua com bandeirinhas → Matinta nos casarões com mangueiras. Entre uma cena e outra fica a noite limpa por 4 s. Matinta, Arrastão e Curupira não têm mais relógio próprio: registram-se em `CENA` e o diretor chama. A cena do museu foi removida.
  - Paraense de coração (07/12/2026): quem já esteve na Grande Belém (`ST.pa.esteve`) e abre o app a mais de 80 km recebe a pergunta "Fui turista e já fui embora" / "Não, sou de Belém". O turista vai pra página secreta `#s-saudade` (fora do menu; botão no Perfil só pra ele) com o quiz `PAQ` de 7 perguntas. Acertando todas: certificado em canvas (horizontal no desktop ≥900px, vertical no celular) com foto, nome e @, e bandeirinha do Pará fixa no perfil (`paOk()`). A localização só é conferida em silêncio se o aparelho já deu permissão. Tudo em `ST.pa`, só no aparelho (não vai pro Firestore; a foto nunca sai daqui).
  - Foto de perfil (07/12/2026): depois de criar a conta, o app pede uma foto uma vez (`pedeFoto`, `ST.fotoPedida`). A foto grande (`ST.fotoEu`, 320 px) fica no aparelho. Uma cópia pequena (`ST.fotoMini`, JPEG 96 px, até 20 mil caracteres) vai no `usernames/{user}.foto`. Os amigos a veem (`amFotos`, uma leitura por amigo por abertura do app), e qualquer pessoa logada que buscar o @ também. Ela é gravada em dois passos (primeiro `{uid,nome}`, depois a foto com `merge`), então funciona com as regras antigas e com as novas. Ao entrar em outro aparelho, a foto volta (`cloudPull`). Tocar no avatar troca a foto. No certificado de paraense o app pede outra foto, a da viagem (`ST.pa.foto`), e não gera sem ela.
  - Convites: `renderChat`. Só convite com 👍/👎 e lembrete (.ics / Google Agenda). Os contatos são simulados.
- **Desktop (≥900px, wireframe do dono 07/12/2026):** barra no topo com logo à esquerda e Início, Amigos, Explorar, Perfil à direita (rótulos `.lbd` só no desktop; no celular ficam `.lbm`). Na Início, o slide de eventos (`#hero`) vem logo abaixo, em largura total, com 2 eventos por vez (esquerda e direita), troca automática de par em par a cada 6 s e o sol do Buscar rolê brilhando atrás deles (`.hsol`), e o botão redondo `.slgo` "Buscar rolê" sobre a borda de baixo. Só CSS no `@media(min-width:900px)`; o celular não muda.
- **Modo viagem:** `renderTur` tem 3 roteiros (`GASTRO`, `HIST`, quiz `NQ` da noite com `NOITE_LGBT`). Notas do Google conferidas em 03/12/2026; atualize as notas quando mexer.
- **Sexo e orientação:** opcionais, ficam em `ST.priv` só no aparelho (não vão pro Firestore nem pro perfil público). Orientação LGBT pula a pergunta da cena no quiz da noite.
- **Login:** Firebase (plano Spark) já configurado em `FB_CONFIG`. Entra com Google ou com @usuário + senha. Conta por usuário usa o email sintético `usuario@usuarios.rolezinhos.app` no Firebase Auth (o próprio Auth garante usuário único). O email real no perfil é opcional e não recupera senha. Regras do Firestore em `fonte/firestore.rules`, publicadas à mão no console. Coleções que outras pessoas consultam (`usernames`, `telefones`) só liberam `get` (um documento por vez), nunca `read`/`list`; toda escrita valida os campos com `hasOnly`. Auditoria das 14 falhas feita em 07/12/2026. Revisão de lançamento (27 itens) no mesmo dia: o `build.py` põe no `<head>` o CSP com `upgrade-insecure-requests` e o redirecionamento http→https; scripts de CDN levam `integrity` (SRI) — ao trocar a versão do Leaflet, recalcule o hash; upload de foto aceita só imagem até 20 MB e é recodificado em JPEG.

## Regras do dono
- Não invente eventos, nomes, endereços ou preços. Preço incerto fica como "confira".
- Sem APIs privadas do Instagram, e sem curtir, seguir ou mandar mensagem por lá.
- Nada de force push. Não mude visibilidade nem configurações do repositório.
- Commits com autor `luanfontel <123702521+luanfontel@users.noreply.github.com>`.
- Títulos dos cards em negrito, o resto do texto normal. Texto sempre dentro do card.
- Foto do evento: se há nome próprio (cantor, banda, DJ), use a foto de perfil do artista no Instagram. Se é programação de rotina (karaokê, rodízio, cinema etc.), use a logo do local. Em `build.py`: mapa `LOCAL` (prefixo do id → arquivo em `ev/`) e `CRED` (crédito da foto).
- Nos resultados de busca, os resultados vêm primeiro, logo abaixo dos filtros escolhidos.

## Botões de vidro e saudação da home
- Botões (`.btn`, `.ibtn`, `.chip` e, no computador, o menu de cima `.nav button`) são transparentes estilo vidro (bloco no fim do CSS, `:root .btn…`). Só brilham ao tocar/clicar: `:active` e a classe `.brilha`, posta por um `pointerdown` por 600 ms.
- Home: `#ola` no topo (foto ou iniciais, primeiro nome, "Eaí, que rolê vamos hoje?"); `renderOla()` roda em `renderHome`, `renderPerfil` e `go("inicio")`. Toque abre o perfil.
- Celular: a logo do topo fica escondida (`#s-inicio .brand`). O botão Buscar rolê é um sol amarelo (sem raios: aura que alterna de dourado-sol pra azul-noite a cada 10 s, `aurag`/`auram`) com o solzinho de boné (`img/sol.webp`, recortado da logo, no cache do `fonte/sw.js`) dentro: na barra do celular (`.nav .go .orb`) e no sol grande do computador (`.slgo .solz-g`, sem lupa nem texto).
- Computador, tema escuro: o menu de cima usa `img/logo-h-branca.webp` (sol original + letras brancas), sem a caixa branca. Nos temas claros continua a logo preta.
- Sol grande do computador: o solzinho de boné e a frase "Buscar Rolê" se revezam a cada 9 s (`cvez1`/`cvez2`), e um solzinho pequeno (`.o-sol` com `img/sol.webp`) orbita o botão em pé.
- Modo viagem: verde mais escuro (`--bg:#082014`). Os cards dos roteiros (`.rotb .item`, `.opt`, abas não escolhidas) são de vidro (fundo desfocado) com borda fina amarela brilhante.
- Celular: o Buscar rolê da barra tem 64 px e fica 16 px acima da barra, na frente da faixa do modo viagem.
- Modo viagem: o quiz da Noite paraense (`.nq`, `.nqb`, `.ans`) também é de vidro com texto claro. A aba escolhida da barra não tem fundo: só ícone amarelo com brilho e bolinha embaixo.
