# Build 40 · revisão 15 · a ENTRADA do aplicativo (repaginada + Apple)

**Aprovada na auditoria interna para conferência do coordenador.** Ramo `codex/build40-revisao-15` de `financas-na-estrada-novo`, a partir da revisão 14 (`021330e`). Executado pelo Cláudio. Só o cliente muda; não há SQL nem Edge Function nesta revisão.

[Saída dos testes](TESTES-REVISAO-15.txt) · [Teste](tests/revisao15.py) · Capturas: [telefone](docs/revisao15/entrada-telefone.png), [telefone com Apple](docs/revisao15/entrada-telefone-com-apple.png), [telefone com erro](docs/revisao15/entrada-telefone-erro.png), [computador](docs/revisao15/entrada-computador.png), [computador com Apple](docs/revisao15/entrada-computador-com-apple.png)

## O que mudou

**A porta nova.** A caixa antiga deu lugar a uma composição no desenho das telas internas.

- O fundo é a estrada do herói da tela Hoje (`estrada-proposta.svg`), com o mesmo verde-escuro e o mesmo degradê.
- No computador, a tela tem duas colunas:
  - à esquerda, o convite;
  - à direita, o cartão branco de entrar, com a marca do cabeçalho (logo e "na **Estrada**" em verde, cor conferida no teste).
- No telefone, as colunas empilham: convite em cima, cartão embaixo, tudo visível de uma vez num ecrã de 390 × 844.
- O convite responde em segundos às três perguntas de quem chega:
  - "Entre em segundos com a conta Google que você já usa" (ou "Google ou Apple", quando a Apple estiver ligada);
  - "Cada pessoa vê só os seus dados";
  - "De graça. Não há nada para pagar."

**Nada saiu.**
- O botão `#btnLoginGoogle` continua, com o mesmo provedor e o mesmo retorno.
- A mensagem de erro (`#loginErro`) continua, com o mesmo texto, agora em vermelho e anunciada a leitores de tela.
- O aviso "Reabra com internet…" sem o SDK continua.
- O texto de privacidade "Cada pessoa vê só os seus" continua, no cartão.
- O endereço de demonstração continua a entrar direto, sem tela de entrada.

**Temas.** O aplicativo tem um só tema (claro); não há tema escuro para capturar.

### Entrada com Apple: a decisão da bancada

O botão "Entrar com Apple" está pronto e ligado ao provedor `apple` do Supabase (`signInWithOAuth`), com o mesmo tratamento de erro do Google. **Ele aparece sozinho só quando o provedor estiver ligado no painel.**

- **Por que esconder.** Com o provedor desligado, `signInWithOAuth` não devolve erro ao aplicativo: o navegador sai para o Supabase e cai numa página de erro em texto cru. Para quem chega de um grupo de motoristas, um botão que leva a uma página quebrada é pior que não ter o botão.
- **Por que "sozinho" e não uma chave manual.** A tela pergunta ao próprio Auth quais provedores estão ativos (`GET /auth/v1/settings`, com a chave pública, permitido pela CSP).
  - Quando o dono ligar a Apple no painel, o botão aparece em todos os aparelhos sem nova revisão.
  - A forma da resposta (`external.apple`) foi VERIFICADA no código-fonte do Supabase Auth (`internal/api/settings.go`), não no projeto vivo, que não consigo alcançar daqui.
- **Na dúvida, esconder.** Sem resposta, resposta com erro, sem internet ou sem o SDK, o botão fica escondido.
- **A chave simples pedida existe.** `ENTRADA_APPLE`, no topo da função de entrada em `app.js`, aceita:
  - `"auto"` (padrão);
  - `false`, para nunca mostrar;
  - `true`, para forçar.

### Ajustes de compatibilidade depois da entrada

Os dois só mudam algo para contas Apple. Para quem entra com Google, a tela fica idêntica.

- **Nome no topo.** Uma conta Apple pode chegar sem nome (o fluxo OAuth da Apple não o envia). Ela também pode chegar sem e-mail. O código antigo chamava `email.split` e quebraria. Agora cai para a primeira parte do e-mail e, sem e-mail, para "Motorista".
- **Perfil.** O Perfil dizia "entrar com o seu Google". Para contas Apple passa a dizer "Apple ID".

### Testes: correção de uma fragilidade da revisão 14

A CSP da revisão 14 proíbe `eval`. O `wait_for_function` do Playwright com um texto usa `eval` sempre que precisa de verificar a condição mais de uma vez. Por isso, falhou uma vez nesta suíte (`revisao12.py`, EvalError). Isto foi provado à parte com uma página mínima. As 46 esperas dos testes passaram para a forma de função (`"() => (…)"`), que o Playwright avalia uma vez só, e a fragilidade desapareceu. Nenhuma condição mudou.

## Ativar a Apple (passos fora do código, do dono)

> **Custo:** a Apple exige o Apple Developer Program pago, 99 USD por ano (preço em moeda local na inscrição). Isto vai contra o orçamento zero do projeto; a decisão é do dono. Sem a assinatura, o botão simplesmente não aparece e nada mais muda.

1. **Inscrição.**
   - Inscrever-se no Apple Developer Program com uma Apple Account com verificação em dois passos.
   - Anotar o **Team ID** (10 caracteres, no canto superior direito do Apple Developer).
2. **App ID.**
   - Em *Certificates, Identifiers & Profiles → Identifiers*, criar um **App ID** (por exemplo `com.financasnaestrada.app`) com a capacidade **Sign in with Apple**.
   - Deixar em branco o endpoint de notificações servidor-a-servidor (o Supabase não o usa).
3. **Services ID.**
   - Em *Identifiers*, criar um **Services ID** (por exemplo `com.financasnaestrada.web`). É este o "Client ID" da web.
   - Ativar nele **Sign in with Apple** e configurar:
     - *Domains and Subdomains*: `jlnsyyvrnnqwafrsyyob.supabase.co`;
     - *Return URLs*: `https://jlnsyyvrnnqwafrsyyob.supabase.co/auth/v1/callback`.
4. **E-mail.** Em *Services → Sign in with Apple for Email Communication*, registar o domínio ou e-mail de envio. Assim, as contas com "Ocultar meu e-mail" continuam a receber mensagens, se um dia houver.
5. **Chave de assinatura.**
   - Em *Keys*, criar uma chave com **Sign in with Apple**, ligada ao App ID.
   - Descarregar o arquivo `AuthKey_XXXXXXXXXX.p8` e guardá-lo em lugar seguro. Só se descarrega uma vez, e nunca vai para o repositório.
   - Anotar o **Key ID**.
6. **Segredo do cliente.** Gerar o segredo (um JWT) com a ferramenta da página "Login with Apple" da documentação do Supabase. A ferramenta corre no navegador e a chave não sai dele; não funciona no Safari, usar Chrome ou Firefox. Ela pede o Team ID, o Services ID, o Key ID e o `.p8`.
7. **Supabase → Authentication → Providers → Apple.**
   - Ligar o provedor.
   - Em **Client IDs**, pôr o Services ID (o primeiro da lista, se um dia houver app nativo).
   - Em **Secret Key**, colar o segredo do passo 6.
   - Salvar.
   - O endereço de retorno do aplicativo é o mesmo do Google e já está permitido.
8. **Conferir no telefone.** Abrir o aplicativo oficial sem sessão.
   - O botão "Entrar com Apple" deve aparecer sozinho abaixo do Google.
   - Tocar nele e entrar.
   - Confirmar que a conta nova vê só os seus dados (começa vazia).
9. **Lembrete obrigatório a cada 6 meses.** A Apple exige um segredo novo a cada 6 meses no fluxo web: repetir o passo 6 e colar o segredo no passo 7. **Se esquecer, a entrada com Apple deixa de funcionar.**
   - Nesse caso, o botão continua visível (o provedor segue ligado), mas a Apple recusa a entrada. A conta Google não é afetada.
   - Se o `.p8` se perder ou vazar, revogá-lo no Apple Developer e criar outro.

**Limites conhecidos com a Apple:**
- O nome da pessoa não vem no fluxo web: o topo mostra a primeira parte do e-mail.
- Com "Ocultar meu e-mail", esse e-mail é um endereço de reencaminhamento da Apple.
- O dono continua a entrar com o Google. A tela Desenvolvedor depende do UUID do dono, e uma conta Apple do dono seria outra conta.

**Marcas nos botões (PENDENTE, decisão do dono).** Os dois botões são só texto, no padrão de cores de cada marca (branco com contorno para o Google, preto para a Apple). Não desenhei os logotipos à mão. As diretrizes da Apple e do Google preferem os ativos oficiais, que cada empresa oferece para download:
- Apple: *Apple Design Resources*, "Sign in with Apple";
- Google: *Sign in with Google branding guidelines*.

Se o dono quiser os logotipos, basta colocar esses arquivos em `assets/` e acrescentar um `<img>` em cada botão: o desenho já reserva o espaço.

## Testes

- **`tests/revisao15.py`**, em fontes e minificado. Corre o cliente no endereço oficial simulado, com um Supabase falso e sem tráfego externo. Confere:
  - Google: o botão aparece e chama `google` com retorno ao próprio aplicativo;
  - erro devolvido e erro lançado: a mesma mensagem aparece e some ao tentar de novo;
  - Apple escondida com o provedor desligado ou o Auth sem resposta;
  - Apple visível com o provedor ligado, logo abaixo do Google e da mesma largura; chama `apple`, com o mesmo erro;
  - sem SDK: botões desligados e o aviso de sempre;
  - na demonstração: nenhuma tela de entrada e nenhuma consulta ao Auth;
  - marca do cabeçalho e frases de privacidade e gratuidade;
  - nenhuma violação da CSP;
  - de 320 a 1.440 px: sem rolagem lateral, botões com pelo menos 48 px de altura, duas colunas só acima de 800 px.
- O teste falha na revisão 14, que não tem o botão da Apple nem a versão 15.
- `python tests/revisao15.py --capturas` gera as cinco capturas.
- `npm test` com código 0, incluindo o teste SQL da revisão 14 num Postgres real. Versão 40 · revisão 15, cache `40.15`.
- SHA-256 do `app.min.js` entregue e testado por HTTP: `1b556fba72929a0b8e9a95cad7b4708e30f20c99a89ee2c2be645e0c380a085b`.

## Auditoria

Fiz cinco críticas, uma por ângulo, e um julgamento final. Régua de 0 a 1.000, com corte de 700. **As notas são a minha própria avaliação técnica, não uma revisão independente.**

| Crítica | Nota | Evidências e limites |
| --- | ---: | --- |
| Fidelidade ao pedido | 860 | Porta no desenho atual, nos dois tamanhos; Apple ao lado do Google, ligada ao provedor certo, com o mesmo erro; texto de privacidade e comportamento da demonstração mantidos; secção "Ativar a Apple". Limite: os botões não têm os logotipos oficiais (explicado acima). |
| Primeira impressão de quem chega | 820 | As três mensagens (entra, só vê o seu, de graça) estão antes do botão, nos dois tamanhos. Limite: não testei com motoristas reais; isso é com o coordenador. |
| Segurança e honestidade | 870 | Nenhuma promessa a mais. Não digo "ninguém mais vê os seus dados", porque a tela Desenvolvedor do dono lê totais de todos. A consulta ao Auth usa só a chave pública, já presente no aplicativo, e passa pela CSP. O botão nunca leva a uma página de erro. |
| Verificação | 800 | Teste em navegador real com provedores simulados, em fontes e minificado, e capturas conferidas a olho. Limites: o Supabase e a Apple verdadeiros não foram tocados (sem rede para o projeto); a resposta de `/auth/v1/settings` foi verificada no código-fonte do Auth, não no projeto vivo. |
| Preservação e regressão | 880 | Nenhum fluxo depois da entrada mudou para quem usa Google; suíte inteira passando; uma fragilidade de testes herdada da revisão 14 foi corrigida sem mudar condições. |
| **Juiz** | **845** | **Aprovada para conferência.** Pendências expressas: olhar a tela no telefone do dono; decidir sobre a assinatura da Apple (custo) e sobre os logotipos oficiais. |
