"""Importa para fonte/eventos.json os eventos de https://ihoje.com/belem/eventos/todos (coleta de 05/12/2026).
Entrada: lista de linhas 'titulo ¦ local · Belém ¦ dia, dd de mes ¦ · HH:MM ¦ slug' (E:/claude-temp/ihoje.txt).
Só entra o que não existe ainda. Preço sempre 'Confira' (o iHoje não informa), sem foto própria (usa a da categoria)."""
import json, re, sys, unicodedata

SRC = sys.argv[1] if len(sys.argv) > 1 else "E:/claude-temp/ihoje.txt"
P = "fonte/eventos.json"
MES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6, "nov": 11, "dez": 12}
BAIRRO = {"Studio Pub": "Batista Campos", "Café com Arte": "Nazaré", "Açaí Biruta": "Cidade Velha",
          "Casa Apoena": "Cidade Velha", "Casarão Boulevard": "Campina", "Mangueirão": "Mangueirão"}

# slug (prefixo) -> (título do app, lugar, gênero, categoria, observação opcional). Fora desta lista não entra.
ENTRA = {
    "spectron-club-boate-liv": ("Spectron Club: Boate Liv", "Barka", "Balada", "musica", ""),
    "inner-presents-the-selectors": ("Inner presents The Selectors", "Space Club", "Festa", "musica", ""),
    "house-on-the-bay": ("House on the Bay", "Amazon City House", "Festa", "musica", ""),
    "meta-esquema-5-anos-com-dj-kl-jay": ("Meta/Esquema 5 anos com DJ KL Jay", "BDR | Bar da Residência", "DJ", "musica", ""),
    "confra-da-noize-07-12-casarao-boulevard": ("Confra da Noize no Casarão Boulevard", "Casarão Boulevard", "Festa", "musica", ""),
    "quarta-autoral-orp-20": ("Quarta Autoral ORP #20", "Studio Pub", "Autoral", "musica", ""),
    "dark-system-criminal-hi-tech-belem-pa-amazonia": ("Dark System: Criminal Hi-Tech", "Local a confirmar", "Festa", "musica", "Local ainda não divulgado."),
    "so-toca-pop-especial-bts": ("Só Toca Pop: Especial BTS", "Studio Pub", "Pop", "musica", ""),
    "festa-da-paz": ("Festa da Paz", "Parque dos Igarapés", "Festa", "musica", ""),
    "pedro-marques-na-dose-certa-audio-visual": ("Pedro Marques: Na Dose Certa (Audio Visual)", "Alto do Parque", "Show", "musica", ""),
    "aniversario-nelsinho-rodrigues": ("Aniversário Nelsinho Rodrigues", "Açaí Biruta", "Festa", "musica", ""),
    "gravacao-show-ao-vivo-jornada-18-anos": ("Gravação de show ao vivo: Jornada 18 Anos", "Teatro da Usina da Paz (Icoaraci/Outeiro)", "Show", "cultura", ""),
    "abbey-monsters-apresenta-alibi-de-orfeu-vinyl-laranja-e-junoplast-cave": ("Abbey Monsters: Álibi de Orfeu, Vinyl Laranja e Junoplast Cave", "Studio Pub", "Rock", "musica", "O iHoje informa o endereço Rua Presidente Pernambuco, 277, o mesmo do Studio Pub."),
    "jamboo-jams-disco-funk-soul-studiopub-17-12": ("Jamboo Jams: Disco, Funk & Soul", "Studio Pub", "Disco, funk e soul", "musica", ""),
    "noite-mistica": ("Noite Mística", "Travessa Mauriti, 2890", "Festa", "musica", "Endereço informado no iHoje: Travessa Mauriti, 2890, Marco."),
    "progzaco-jardim-do-eden": ("Progzaço: Jardim do Éden", "Local a confirmar", "Rock progressivo", "musica", "Local ainda não divulgado."),
    "benja-30-anos-de-dj-em-belem": ("Benja: 30 anos de DJ em Belém", "Café com Arte", "DJ", "musica", ""),
    "para-hits-na-casa-apoena-felipe-cordeiro-orquestra-aerofonica-sandrinha-e-dj-estamyna": ("Pará Hits na Casa Apoena", "Casa Apoena", "Música paraense", "musica", "Com Felipe Cordeiro, Orquestra Aerofônica, Sandrinha e DJ Estamyna."),
    "fim-de-tarde-com-virtudao-edicao-natal-no-afluar": ("Fim de Tarde com Virtudão (edição Natal)", "Restaurante Afluar", "Fim de tarde", "musica", ""),
    "afterparty-is-calling-presents-apic-one-year": ("Afterparty Is Calling: APIC One Year", "Local a confirmar", "Afterparty", "musica", "Local ainda não divulgado."),
    "ensaios-da-anitta-2027-belem": ("Ensaios da Anitta 2027 em Belém", "Estacionamento do Mangueirão", "Pop", "musica", ""),
    "bloco-da-pop-show-acai-biruta": ("Bloco da Pop Show", "Açaí Biruta", "Bloco", "musica", ""),
    "pra-sempre-cringe-belem-pa": ("Pra Sempre Cringe", "Studio Pub", "Pop", "musica", ""),
    "after-das-maiorais-dom-vraah": ("After das Maiorais: Dom + Vraah", "Liv Club", "After", "musica", ""),
    "karoke-kpop-merry-go": ("Karaokê K-pop: Merry Go", "Rua Ajax de Oliveira, 183", "Karaokê K-pop", "geek", "Endereço informado no iHoje: Rua Ajax de Oliveira, 183."),
    "turne-dominguinho-belem": ("Turnê Dominguinho em Belém", "Hangar", "Show", "musica", ""),
    "bloco-do-ilove-acai-biruta": ("Bloco do iLove", "Açaí Biruta", "Bloco", "musica", ""),
    "zimbra-em-belem-tour-azul-10-anos": ("Zimbra: Tour Azul 10 Anos", "Studio Pub", "Rock", "musica", ""),
    "turne-musica-urbana-capital-inicial": ("Turnê Música Urbana: Capital Inicial", "Hangar", "Rock", "musica", ""),
    "buena-vista-social-orchestra-em-belem": ("Buena Vista Social Orchestra em Belém", "Botequim", "Show", "musica", ""),
    "pagode-do-nt-bdr": ("Pagode do NT", "BDR | Bar da Residência", "Pagode", "musica", ""),
    "grungenation-festival": ("Grungenation Festival", "Na Figueredo", "Rock", "musica", ""),
    "um-rock-para-giselle-griz": ("Um Rock para Giselle Griz", "Teatro Waldemar Henrique", "Rock", "musica", ""),
    "aniversario-11-anos-ilove-pagode": ("Aniversário de 11 anos do iLove Pagode", "Açaí Biruta", "Pagode", "musica", ""),
    "i-love-pagode-11-anos-espalhando-amor-apresenta-chininha": ("iLove Pagode 11 anos: Chininha", "Açaí Biruta", "Pagode", "musica", ""),
    "reveillon-da-cidade-acai-biruta": ("Réveillon da Cidade no Açaí Biruta", "Açaí Biruta", "Réveillon", "festival", ""),
    "reveillon-do-parque-alto-do-parque": ("Réveillon do Parque", "Alto do Parque", "Réveillon", "festival", ""),
    "energy-atlantis-reveillon": ("Energy Atlantis Réveillon", "Ilha de Cotijuba", "Réveillon", "festival", ""),
}


def sem_acento(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()


E = json.load(open(P, encoding="utf-8"))
ids = {e["id"] for e in E}
novos = []
for ln in open(SRC, encoding="utf-8").read().splitlines():
    t, lug, dt, hr, slug = [x.strip() for x in ln.split("¦")]
    base = re.sub(r"-(Bmn7|92ZM)[A-Za-z0-9]+$", "", slug)
    if base not in ENTRA:
        continue
    d, m = re.search(r"(\d+) de (\w+)", dt).groups()
    data = f"{2027 if MES[m] < 6 else 2026}-{MES[m]:02d}-{int(d):02d}"
    hh, mm = re.search(r"(\d+):(\d+)", hr).groups()
    hora = f"{int(hh)}h" + (mm if mm != "00" else "")
    titulo, lugar, g, cat, obs = ENTRA[base]
    eid = "ihoje-" + "-".join(base.split("-")[:4]) + "-" + data.replace("-", "")
    if eid in ids or any(e["data"] == data and e["lugar"] == lugar and e["t"] == titulo for e in E):
        continue
    ev = {"id": eid, "cat": cat, "d": (f"{titulo}. " + (obs + " " if obs else "") + "Divulgado na agenda do iHoje; confira valores e ingressos na página do evento.").replace("..", "."),
          "data": data, "fonte": "https://ihoje.com/events/" + slug, "fonteNome": "iHoje", "g": g, "hora": hora,
          "lugar": lugar, "preco": "Confira", "sit": "a", "t": titulo, "vibe": "b"}
    b = BAIRRO.get(lugar)
    if b:
        ev["bairro"] = b
    ids.add(eid)
    novos.append(ev)

E.extend(novos)
open(P, "w", encoding="utf-8", newline="").write(json.dumps(E, ensure_ascii=False))
print(len(novos), "eventos adicionados;", len(E), "no total")
for e in novos:
    print(e["data"], e["hora"], e["t"], "|", e["lugar"])
