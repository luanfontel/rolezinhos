# Lançar o Rolê Belém no iPhone (passo a passo)

O projeto iOS já está pronto em `app/ios` (pacote `br.com.rolebelem.app`, versão 1.1, build 2, permissão de localização em português, sem criptografia própria declarada). Falta só compilar e enviar num Mac.

## 1. Conta Apple Developer
- https://developer.apple.com/programs/ (US$ 99 por ano). A aprovação pode levar de algumas horas a dias.
- Em https://appstoreconnect.apple.com, aceite os acordos (inclusive o de apps gratuitos).

## 2. No Mac (Xcode e Node)
```
git clone https://github.com/luanfontel/rolezinhos.git
cd rolezinhos
python3 fonte/build.py
cd app
npm install
python3 montar_app.py
npx cap sync ios
npx cap open ios
```
O projeto iOS usa **Swift Package Manager** (não precisa de CocoaPods). Se `npx cap add ios --packagemanager SPM` disser que falta CocoaPods, é um bug do Capacitor 7.6 (compara "spm" com "SPM"); o projeto já está criado, basta `npx cap sync ios`. Versão mínima: iOS 15 (o Xcode 27 não aceita menos). O app usa o ciclo de vida por cenas (`SceneDelegate` em `AppDelegate.swift` e `UIApplicationSceneManifest` no `Info.plist`): sem isso o iOS 27 fecha o app logo ao abrir.

No Xcode: clique no projeto **App** > aba **Signing & Capabilities** > marque "Automatically manage signing" e escolha seu **Team**. O Bundle Identifier deve ficar `br.com.rolebelem.app`.

## 3. Criar o app na App Store Connect
- Meus Apps > + > Novo app > iOS. Nome: Rolê Belém. Idioma principal: Português (Brasil). Bundle ID: br.com.rolebelem.app. SKU: rolebelem.
- Textos: use os da `app/loja/ficha-da-loja.md` (descrição, categoria Eventos ou Estilo de vida, URL de suporte https://rolebelem.com, política https://rolebelem.com/privacidade.html).
- **Privacidade do app** (etiquetas): localização (só no aparelho, não vinculada), identificadores e dados de contato do perfil (nome, @usuário, e-mail opcional) para funcionamento do app, nada usado para rastreamento nem publicidade.
- **Classificação etária:** informe "referências a álcool" (bares e festas); provavelmente 17+.
- **Exclusão de conta:** já existe em Perfil > Excluir minha conta (a Apple exige).
- Capturas de tela: a Apple pede tamanhos exatos (iPhone 6,9": 1320x2868 ou 6,5": 1284x2778). As artes de `app/loja/prints` têm 1080x1920 e **não servem**: tire prints no simulador do Xcode ou redimensione.

## 4. Enviar a compilação
Xcode: escolha "Any iOS Device (arm64)" > menu **Product > Archive** > **Distribute App > App Store Connect > Upload**. Em alguns minutos a compilação aparece em TestFlight.

## 5. TestFlight e revisão
- Teste primeiro no TestFlight (interno, sem revisão). Depois, em "Versão do app", escolha a compilação e envie para revisão.
- **Notas para o revisor** (a Apple costuma recusar app que é só um site, regra 4.2): explique que o app tem localização com mapa de rolês próximos, aviso por notificação antes do evento (tela do evento > "Me avise antes de começar"), compartilhamento pelo menu do iPhone, vibração ao favoritar e fazer check-in, conta com login e exclusão, favoritos, check-ins, convites e modo viagem, e que o login é opcional (o conteúdo abre sem conta). Se pedirem login, crie uma conta de teste e coloque @usuário e senha nas notas.
- Recursos nativos já ligados (plugins `@capacitor/local-notifications`, `@capacitor/share` e `@capacitor/haptics`): por isso o passo 2 usa `npm install` (não `npm ci`), que atualiza o `package-lock.json`; faça commit dele depois.

## Atualizações
Mude `MARKETING_VERSION` e `CURRENT_PROJECT_VERSION` (sempre maior) a cada envio, rode `python3 montar_app.py` e `npx cap sync ios` antes do Archive.
