# Campanário Mobile 0.1.0 — laboratório independente

Primeiro protótipo para Android e navegador móvel. Não modifica o Campanário Desktop nem a implementação E. O computador executa o Ollama; o celular não instala um LLM. A ponte Python usa somente a biblioteca padrão. A interface é híbrida (Java + WebView com HTML/CSS/JS locais), não Jetpack Compose. Esta escolha reduz dependências e permite testar a mesma interface pelo navegador.

## 1. Teste agora, sem instalar APK

1. Extraia o ZIP no Windows. Verifique `py -3 --version` (Python 3.10+) e `ollama list`. O modelo padrão é `gpt-oss:20b`.
2. Execute `INICIAR_SERVIDOR.bat`. Mantenha a janela aberta. Será mostrado um token privado persistente, gerado na primeira execução. Não envie o token a ninguém. Ele fica em `server-bridge/token.local`, ignorado pelo Git.
3. No PC, abra `http://127.0.0.1:8765/`. Vá em Ajustes, cole o token, teste a conexão e envie uma mensagem. O navegador local pode pedir permissão de localização, mas o GPS de PC não é um teste do Android.
4. Instale [Tailscale](https://tailscale.com/download) no PC e no Android. Entre na mesma rede privada (tailnet). Ative MagicDNS e certificados HTTPS nas configurações administrativas do Tailscale se solicitado. Não use Funnel.
5. No PowerShell do PC, aberto como administrador, execute `tailscale serve --bg http://127.0.0.1:8765`. Caso o comando não esteja no PATH, use `& 'C:\Program Files\Tailscale\tailscale.exe' serve --bg http://127.0.0.1:8765`. Siga instruções do Tailscale se ele pedir habilitação do Serve. Use `tailscale serve status` para ver a URL HTTPS. O nome de máquina e domínio reais serão diferentes em cada instalação.
6. No celular, abra a URL HTTPS mostrada, com Tailscale conectado. Cole o token em Ajustes. Desligue o Wi-Fi e teste com dados móveis. Se não conectar, confira o estado do Tailscale, as permissões da tailnet, a URL e se o PC continua ligado. O servidor escuta apenas localhost, não o endereço público nem toda a LAN.
7. A versão navegador pode ser adicionada à tela inicial pelo menu do navegador, mas não é uma PWA offline completa. A página não carrega se o PC estiver inacessível e ela não tiver sido mantida aberta.

Para encerrar o acesso privado: `tailscale serve reset` (isso remove configurações Serve existentes nessa máquina; verifique antes se há outros serviços). Ctrl+C encerra a ponte. Não abra a porta 8765 no roteador, não exponha o Ollama e não use Funnel. O Tailscale depende de serviço externo para coordenação/retransmissão em alguns casos; não equivale a uma infraestrutura 100% independente.

## 2. Gerar APK no GitHub (sem Android Studio)

Crie um repositório GitHub seu, separado do Campanário Desktop. Envie o conteúdo desta pasta, incluindo `.github/workflows/android.yml`, sem tokens ou chaves. Pelo terminal, se Git estiver instalado:

```
git init
git add .
git commit -m "Campanario Mobile 0.1.0"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
git push -u origin main
```

Na aba Actions, selecione **Android build > Run workflow**. O workflow gera um artefato ZIP `Campanario-Mobile-debug` com `app-debug.apk`. Extraia-o e instale no Android autorizando a fonte. Builds debug de runners diferentes não têm garantia de compartilhar assinatura; use-os somente para teste. Para uma instalação duradoura, prefira a release assinada abaixo. Não há APK pré-compilado neste pacote porque o ambiente de criação não possui SDK/Gradle nem acesso aos servidores de download. A compilação ainda não foi validada; o primeiro workflow é também um teste de compilação.

O app usa Android 8.0 ou superior (API 26). Em Ajustes, informe a URL HTTPS do Serve (sem caminho) e o token. O aplicativo não aceita HTTP. Se você quiser compilar localmente, instale JDK 17, Android SDK plataforma 35, build-tools 35.0.0 e Gradle 8.9; execute `gradle -p android :app:assembleDebug`.

## 3. Releases assinadas e atualização no aplicativo

Use um repositório **público** para as releases que o app verificará (não coloque dados pessoais, documentos, tokens ou chaves no repositório). Um repo privado pode gerar APK pelo Actions, mas a atualização automática daqui não autentica em repositórios privados. Nunca embuta PAT no app. Gere uma chave de assinatura uma única vez, no PC com JDK:

```
keytool -genkeypair -v -keystore campanario-release.jks -alias campanario -keyalg RSA -keysize 3072 -validity 10000
```

Guarde a chave fora do repositório e faça backup seguro. No PowerShell, para copiar o base64 ao clipboard (não publique):

```
[Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path .\campanario-release.jks))) | Set-Clipboard
```

Em Settings > Secrets and variables > Actions, configure `ANDROID_KEYSTORE_BASE64`, `ANDROID_STORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`. O alias do exemplo é `campanario`. Depois limpe o clipboard. Crie a primeira tag:

```
git tag v0.1.0
git push origin v0.1.0
```

O workflow compila e publica `Campanario-Mobile.apk` se a assinatura e os testes passarem. Baixe essa release para a instalação inicial. Se instalou o debug antes, será necessário desinstalá-lo (perde dados locais) devido à diferença de assinatura. Para atualizações futuras, aumente `versionCode` e `versionName` em `android/app/build.gradle`, faça commit, crie tag correspondente e envie. Não reutilize tags. No app, preencha dono/repo em Ajustes e toque em Verificar atualização. O app consulta a release pública, exige digest SHA-256 do GitHub, verifica digest, pacote, versão e certificado do APK antes de abrir o instalador Android. Se o digest estiver indisponível, recusa a instalação automática. O Android também faz sua verificação e pede confirmação. Não há instalação silenciosa. O fluxo completo ainda requer teste em Android real.

## 4. O que a versão contém

- Tela inicial e navegação, histórico de chat separado por Morgana/Todd, interface em português. Personalidades provisórias próprias da ponte; não são as personalidades definitivas do Desktop.
- API autenticada, conexão HTTPS privada via Tailscale, acesso direto ao Ollama local, resposta não streaming, limite de histórico e uma geração simultânea. Sem execução remota de comandos, sem acesso a arquivos do PC.
- Localização sob demanda, mapa online centralizado no GPS com zoom e atribuição OpenStreetMap. O serviço de tiles recebe a área visualizada; o mapa só carrega ao toque. Sem rotas, navegação ou mapas offline. Uso individual, sem download em massa. O mapa externo compartilha coordenadas com o site aberto.
- Patrulha inicial: registro manual de coordenadas no dispositivo, com opção de apagar. Não é o modo Patrulha do Desktop. Sem vigilância, análise de terceiros, rastreamento em segundo plano ou transmissão de GPS ao servidor.
- Notas locais; histórico, notas e eventos ficam no armazenamento privado do WebView (ou armazenamento do navegador), não sincronizados e não criptografados individualmente. Token Android protegido por Keystore; navegador usa sessionStorage. Limpar dados/desinstalar apaga registros.
- Verificação e instalação assistida de APKs de releases públicas, com verificações descritas acima.

## 5. Integração futura

Trocar a chamada interna ao Ollama por um adaptador para a API real do Campanário Desktop depois da entrega E. O contrato atual está em `API.md`. Não presumimos que a API E exista. Voz, streaming, notificações remotas, sincronização, notícias e rotinas são próximos marcos, não funcionalidades prontas.

## 6. Testes e limites

Execute `py -3 -m unittest discover -s tests -v`. Os testes usam um Ollama simulado e verificam a API HTTP, não a qualidade de respostas reais. `node --check android/app/src/main/assets/app.js` valida sintaxe JS. A compilação Android, assinatura de release, atualização real, GPS, rede móvel e Ollama real devem ser validados no seu ambiente. O teste adicional em Chromium foi bloqueado por política do ambiente (ERR_BLOCKED_BY_ADMINISTRATOR); não houve validação visual automatizada. A interface não é um mecanismo de segurança certificado. Mantenha a tailnet restrita aos seus dispositivos, proteja o token e não exponha o servidor publicamente.
