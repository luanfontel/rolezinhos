# Ficha da Play Store: Rolê Belém

Tudo abaixo vai nos campos do Google Play Console (Crescimento > Presença na loja > Página principal da loja). Idioma: Português (Brasil).

## Dados do app
- **Nome (30 caracteres):** Rolê Belém
- **Pacote:** br.com.rolebelem.app
- **Categoria:** Eventos (ou Estilo de vida)
- **Contato do desenvolvedor:** e-mail e site https://rolebelem.com
- **Política de privacidade (URL):** https://rolebelem.com/privacidade.html
- **App gratuito, sem anúncios, sem compras no app.**

## Descrição curta (80 caracteres)
Eventos, lugares e roteiros de Belém e região, num só app. Grátis.

## Descrição completa
O Rolê Belém é o seu buscador de rolês em Belém e região. Veja o que acontece hoje e nos próximos dias, descubra lugares e monte seu roteiro, tudo num só lugar e de graça.

O QUE VOCÊ ENCONTRA
• Agenda de eventos: shows, feiras, festas, cultura, gastronomia e encontros, com data, horário, local e valor da entrada. Preço incerto aparece como "confira".
• Buscar rolê: digite o que você quer (brega, pizza, museu, ilha) ou responda quatro perguntas rápidas e o app sugere.
• Explorar: sugestões por clima (tomar uma, jogar, natureza, comer bem, festa) e por faixa de preço, do grátis ao exclusivo.
• Rolês perto de você: um mapa mostra os rolês próximos da sua localização em tempo real. Sua posição fica só no aparelho, não é salva nem enviada.
• Modo viagem: três roteiros prontos para quem está de passagem (gastronômico, histórico e noite).
• Quase 300 lugares: museus, praças, bares, casas de show e passeios, com Instagram, site e os eventos de cada um.
• 10 cidades: Belém, Mosqueiro, Ananindeua, Marituba, Benevides, Santa Bárbara do Pará, Santa Izabel do Pará, Castanhal, Bragança e Salinópolis.
• Convites e favoritos: salve os rolês que você quer ir e convide a galera.
• Achar amigos pelo número de celular, se você quiser ser encontrado.

Os eventos vêm de perfis públicos e de fontes oficiais. Confira sempre horário e valor com o organizador antes de sair de casa.

Siga no Instagram: @role.belem

## Textos para o formulário
- **Anúncios:** não contém anúncios.
- **Classificação de conteúdo:** responda o questionário como app de informação/eventos sem violência nem conteúdo sensível; o app cita eventos com bebida alcoólica (bares), então informe "referência a álcool" se o questionário perguntar.
- **Público-alvo:** 18 anos ou mais (por causa de eventos em bares e festas).

## Segurança dos dados (formulário "Segurança dos dados")
Responda com o que o app faz hoje:
- **Localização aproximada e precisa:** coletada só quando a pessoa usa o mapa; usada apenas no aparelho, **não** enviada nem compartilhada. Opcional.
- **Informações pessoais (nome, @usuário, e-mail opcional, bairro):** coletadas ao criar conta, guardadas no Firebase (Google), usadas para a conta e os amigos. Podem ser apagadas pelo usuário. Dados criptografados em trânsito.
- **ID de usuário (login do Firebase):** coletado, para a conta funcionar.
- **Número de celular:** só se a pessoa ativar "me achar pelo número"; guardado apenas como código (hash).
- **Sexo e orientação sexual (opcionais):** ficam só no aparelho, não são enviados.
- Nenhum dado é vendido ou usado para publicidade.
- **Exclusão de conta:** o Google Play exige um caminho para pedir a exclusão. Hoje não há botão no app: use o e-mail de contato da política de privacidade e deixe isso informado (ver pendências).

## Imagens (pasta app/loja)
- Ícone: icone-512.png (512 x 512)
- Gráfico de recursos: grafico-1024x500.png
- Capturas de tela do celular (mínimo 2, máximo 8): prints/print-1.png a print-7.png (1080 x 1920). São artes de divulgação com as telas do app; se preferir capturas reais do app instalado, troque depois.

## Envio
1. Crie a conta de desenvolvedor em https://play.google.com/console (US$ 25, uma vez).
2. Crie o app, preencha esta ficha e envie `app-release.aab` em Testes internos primeiro.
3. Contas pessoais novas precisam de teste fechado com 12 testadores por 14 dias antes de produção.
4. Ao ativar a "Assinatura de apps do Google Play", mantenha a chave em app/chaves como chave de envio e faça cópia dela fora do computador. Sem ela não dá para atualizar o app.

## Pendências antes de publicar
- Botão ou fluxo de **exclusão de conta** dentro do app (exigido pela Play para apps com login).
- A política (`privacidade.html`) já cita localização, Firebase e pedido de exclusão por contato, mas **não fala da busca de amigos por número de celular**: acrescente um parágrafo antes de publicar.
- Se quiser, voltar o login com Google no app (plugin nativo + SHA-1 no Firebase).
