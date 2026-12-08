# Campanario Mobile 0.9.1 - candidato Android

Base: projeto Android original presente no ZIP Campanario Desktop 3.2.11. O Desktop nao foi modificado. O modo principal abre diretamente a interface responsiva do servidor escolhido; o CSS Dark Matter e os scripts originais sao servidos pelo proprio PC, sem duplicacao. O modo Field preserva o cliente Android original (notas, GPS, navegacao e pareamento). Os modos nao compartilham automaticamente credenciais. Nenhum modelo de IA e instalado no celular.

## Gerar APK

Nao ha APK neste pacote: o ambiente de preparacao nao tem Android SDK nem Gradle e nao resolve os servidores de download. O codigo Android novo nao foi compilado nem testado em aparelho. O workflow e um candidato a build.

1. Extraia o ZIP e envie o conteudo da pasta para um repositorio GitHub separado, preferencialmente privado durante os testes. Inclua a pasta oculta `.github`. Nao envie tokens, chaves, dados pessoais ou o Desktop inteiro.
2. Actions > Android build > Run workflow. Quando concluir com sucesso, abra Artifacts > Campanario-Mobile-debug e extraia app-debug.apk. Instale no Android. A assinatura debug pode mudar entre builds, portanto nao use esse canal para atualizacoes permanentes.
3. Alternativa: Android Studio, abra apps/mobile/android. JDK 17, SDK 35, Gradle 8.11.1. Build APK. O wrapper foi ajustado para a versao usada pelo workflow original.

## Conectar

Mantenha o PC, Ollama e Tailscale ligados. O endereco HTTPS que ja funciona na porta 443 pode ser usado para testar a ponte anterior: ele mostrara a interface anterior, nao o Dark Matter do Desktop. Para o visual e a inteligencia do Desktop, inicie o Desktop e confirme que http://127.0.0.1:8770/ mostra a interface original. Essa e a porta documentada na versao 3.2.11; a opcao E pode altera-la.

Para manter a ponte anterior funcionando e publicar o Desktop separadamente na tailnet, use no PowerShell `tailscale serve --bg --https=8443 http://127.0.0.1:8770` e verifique `tailscale serve status`. Use a URL HTTPS retornada com a porta 8443 no aplicativo. Nao use Funnel nem encaminhe portas no roteador. A interface Desktop da versao 3.2.11 pode nao possuir autenticacao propria para todas as rotas: limite a tailnet exclusivamente a dispositivos autorizados e revise as permissoes antes de publicar o Desktop. Nao exponha a API publicamente. O wrapper nao adiciona autenticacao ao servidor.

O modo Desktop nao injeta JavaScript nativo privilegiado; solicita GPS e microfone quando a pagina pedir e o usuario autorizar; o seletor de arquivos usa o Android. Essas integracoes dependem das APIs do navegador e do Desktop e nao foram testadas. Camara, notificacoes remotas, patrulha geral em segundo plano e sincronizacao nova nao foram implementadas. A interface original Field continua acessivel pelo botao Field, e exige o endpoint companion real e pareamento gerado no PC; nao funciona com a ponte experimental Ollama v0.1.0. O modo Desktop, por outro lado, pode abrir a ponte anterior como pagina web.

## Releases

Para atualizacoes permanentes, gere uma chave de assinatura unica com keytool, mantenha backup seguro fora do Git e configure secrets ANDROID_KEYSTORE_BASE64, ANDROID_KEYSTORE_PASSWORD, ANDROID_KEY_ALIAS e ANDROID_KEY_PASSWORD. A tag v0.9.1 aciona o build release assinado e publicacao de Campanario-Mobile.apk e SHA256SUMS.txt. Nao envie chaves ao repositorio. O Field original verifica releases publicas e abre a pagina para baixar a atualizacao; nao instala silenciosamente. Use a mesma chave e incremente versionCode e versionName em cada release. O debug tem identificador .dev e nao e atualizado pela release. O modo Desktop acessa os recursos web atuais do PC automaticamente; atualizacoes da parte nativa requerem novo APK.

## Validacao

TESTES.txt contem os testes logicos originais. A atividade Desktop nova, build Android, assinatura, atualizacao e integracao com a opcao E ainda nao foram validados. Nenhuma alteracao no servidor Desktop foi realizada.
