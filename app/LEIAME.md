# App Rolê Belém (Android e iPhone)

Casca Capacitor que empacota o site. O código do app é o do site (`fonte/roles-em-belem.html`).

## Atualizar o app depois de mudar o site
```
python3 fonte/build.py
cd app
python montar_app.py     # gera app/www
npx cap sync             # copia para android/ e ios/
```

## Gerar o APK de teste (Android)
Ferramentas ficam em `E:\tools` (JDK 21, Android SDK, Gradle em `gradle-home`).
```
cd app/android
$env:JAVA_HOME="E:\tools\jdk21"; $env:ANDROID_HOME="E:\tools\android-sdk"; $env:GRADLE_USER_HOME="E:\tools\gradle-home"
.\gradlew.bat assembleDebug
```
Saída: `app/android/app/build/outputs/apk/debug/app-debug.apk`.
Para a Play Store é preciso um pacote assinado (`bundleRelease`) com chave própria: guarde a chave fora do git.

## iPhone
Só num Mac com Xcode: `cd app && npx cap open ios`, escolha a equipe (Apple Developer) e gere. Ícones e splash saem de `icones.py`.

## Recursos do celular
Só dentro do app (no site não aparecem): botão "Me avise antes de começar" na tela do evento (notificação local 2 h antes, ou às 10h se o evento não tem hora; o aviso fica só no aparelho, em `ST.avisos`), botão de compartilhar pelo menu do sistema e vibração leve ao favoritar e fazer check-in. Código no bloco `NAT` de `fonte/roles-em-belem.html`.

Lembretes do iPhone: botão "Salvar nos Lembretes do iPhone" na tela do evento cria um item no app Lembretes (título, data, local, link do Maps e alerta 2 h antes ou às 10h). Plugin nativo do próprio app, sem pacote externo: `ios/App/App/Lembretes.swift` (EventKit), registrado pela `MainViewController` (classe da tela no `Main.storyboard`). Pede a permissão `NSRemindersFullAccessUsageDescription` do `Info.plist` no primeiro uso. Marca em `ST.lembretes` para não duplicar.

## Limites conhecidos
- O login do Google não abre dentro do app (o botão fica escondido); entra com @usuário e senha.
- O seletor de contatos do navegador não existe no app; a busca de amigos por número digitado funciona.
