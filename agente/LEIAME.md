# Agente de posts do Rolê Belém

Fluxo semanal, sempre com a sua aprovação antes de publicar:

1. `python agente/montar.py` (use `--stories` para renderizar também os 6 stories em vídeo)
   Escolhe os eventos do próximo fim de semana (centro de Belém, só com foto do post), gera o
   carrossel em JPG, a legenda e o `plano.json` em `agente/saida/<sábado>/` (status "pendente").
2. Você revisa os arquivos dessa pasta.
3. `python agente/publicar.py --semana <sábado> --aprovar`  (registra o seu OK)
4. `python agente/publicar.py --semana <sábado> --publicar`  (hospeda as mídias em rolebelem.com/posts e publica
   pela API oficial). Sem aprovação, o script recusa. `--so-simular` mostra o que faria sem publicar.

## Configuração única (publicação)
- Conta do Instagram **Profissional** (Business ou Creator) ligada a uma Página do Facebook.
- App na Meta for Developers com a permissão `instagram_content_publish`; gere um token de longa duração.
- Copie `agente/.env.example` para `agente/.env` e preencha `IG_USER_ID` e `IG_ACCESS_TOKEN`.
  O `.env` e a pasta `saida/` estão no `.gitignore`.

## Regras
- Só API oficial. Nada de curtir, seguir ou mandar mensagem; nada de dirigir o Instagram pelo navegador.
- Eventos de Studio Pub, Black Dog etc.: usar sempre o post individual (veja a memória do projeto).
- O agente não inventa evento: só usa o que está em `agenda.json`.
