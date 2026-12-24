# Build 40 · revisão 21 · os alvos restantes com toque maior, desenho igual

**Aprovada na auditoria interna para conferência do coordenador.** Todos os alvos da lista chegaram a 44 px de toque ou mais, com uma exceção: um ano "do meio" nos Recordes, que só existe com três anos ou mais. "Apagar todos os dados" ficou de fora, como pedido.

- Ramo `codex/build40-revisao-21` de `financas-na-estrada-novo`, a partir da revisão 20 (`594ad97`).
- Executado pelo Cláudio.
- Só o cliente muda: não há SQL nem Edge Function. A mudança é só de estilo (fim do [app.css](app.css)).
- Versão 40 · revisão 21, cache `40.21`.

[Saída dos testes](TESTES-REVISAO-21.txt) · Testes: [revisao21.py](tests/revisao21.py), [medição das áreas](tests/medir21.py)

## Antes e depois, alvo a alvo

Medidas em px, num ecrã de 390, perguntando ao navegador quem responde em cada ponto. O desenho é o mesmo nas duas revisões.

| Tela | Alvo | Toque na 20 | Toque na 21 |
| --- | --- | --- | --- |
| Hoje | Data | 170 × 42 | **170 × 44** |
| Hoje | Gerenciar | 64 × 35 | **64 × 44** |
| Hoje | Ver todos | 62 × 35 | **62 × 44** |
| Hoje | Detalhes | 77 × 35 | **77 × 45** |
| Hoje | Detalhes da semana | 340 × 37 | **340 × 45** |
| Hoje | Já paguei | 87 × 40 | **87 × 44** |
| Metas | Editar meta | 98 × 40 | **99 × 44** |
| Recordes | Primeiro ano da lista | 340 × 39 | **340 × 44** |
| Recordes | Último ano da lista | 340 × 40 | **340 × 45** |
| Recordes | Ano do meio, com 3 anos ou mais | 340 × 39 | 340 × 39 (exceção) |
| Recordes | Ajustar recordes guardados | 203 × 40 | **203 × 44** |
| Perfil | Nova fonte | 90 × 35 | **90 × 45** |
| Perfil | Produto e custo unitário | 340 × 40 | **340 × 45** |
| Perfil | Apagar todos os dados | 270 × 40 | 270 × 40 (excluído) |

A altura é a mesma em 320, 360, 430, 768 e 1.280 px. "Apagar todos os dados" tem 54 de altura em 320 px, porque o texto parte em duas linhas; já era assim.

## Onde foi preciso cuidado

- **A data e as setas.** A data só cresce em altura. Com toques reais, px a px e em nove alturas, a troca de dono muda no máximo 1 px em relação à 20. A meio dos botões não muda nada.
- **Ver todos.** O primeiro lançamento está a 4 px. A área desce só 2 e cresce o resto para cima, onde há espaço. O lançamento não perdeu nenhum toque.
- **Os anos dos Recordes.** Estão encostados uns aos outros, sem espaço. O primeiro cresce para cima e o último para baixo. Na linha entre eles nada mudou.

### A exceção: o ano do meio

Fechado, um ano do meio tem outro ano colado em cima e outro em baixo. Crescer seria abrir o ano errado, por isso fica com 39 px. Só afastar as linhas resolveria, e isso muda o desenho.

## A fronteira: o visível é o mesmo (VERIFICADO)

| Prova contra a 20 | Resultado |
| --- | --- |
| Posição, tamanho e texto de 32.768 elementos, em 120 cenas | 0 diferenças |
| 132 fotos, pixel a pixel: telas inteiras, secções abertas e cada alvo com o foco do teclado | 0 pixels diferentes |
| 15 fotos do Perfil | só muda a linha "revisão 20" para "revisão 21" |

## Testes

- `tests/revisao21.py`, em fontes e minificado:
  - área de cada alvo em 6 larguras, e "Apagar todos os dados" sem mudança;
  - nenhum botão, ligação, secção ou campo de Hoje, Metas, Recordes e Perfil perdeu área, em 2 perfis e 6 larguras, com as secções fechadas e abertas;
  - as três fronteiras acima, com toques reais;
  - toques reais fora do desenho caem na ação certa; dois "Já paguei" seguidos não se tocam.
- O teste apanhou dois erros meus antes da entrega. A data tirava menos de 1 px à seta esquerda, nos cantos arredondados. E "Gerenciar" descia para debaixo da primeira linha de fontes.
- O teste novo falha na revisão 20, logo no primeiro alvo (a data, com 42). A medição mostra os 12 alvos abaixo de 44 nessa revisão.
- `npm test` com código 0, incluindo o teste SQL da revisão 14 num Postgres real.
- SHA-256 do `app.min.js` entregue e testado por HTTP: `f4e35045a497ca00a81a126c59ec1c46e30362f53e1b2c79ce14b9bca2357cda`.

## Limites declarados

- **Não há telefone aqui.** Os toques são os do Chrome em modo de telefone.
- **Ao tocar, o Android pode mostrar um realce por um instante.** Ele pode seguir a área nova e não o desenho. Não consigo medir isso daqui.
- **Só medi os alvos da lista.** Não fiz um levantamento novo do aplicativo inteiro à procura de outros abaixo de 44 px.

## Auditoria

Fiz quatro críticas, uma por ângulo, e um julgamento final. Régua de 0 a 1.000, com corte de 700. **As notas são a minha própria avaliação técnica, não uma revisão independente.**

| Crítica | Nota | Evidências e limites |
| --- | ---: | --- |
| O que o dono pediu | 910 | Todos os alvos da lista na meta, menos o ano do meio, com a razão medida. O excluído não mudou. |
| A fronteira do visível | 950 | Zero diferenças em posições e em pixels, com secções abertas e foco do teclado. |
| Segurança do toque | 890 | Nenhum vizinho perdeu área; data e setas divididas no mesmo sítio, a menos de 1 px. Falta o dedo num telefone real. |
| Preservação e regressão | 900 | Só estilo; nenhuma ação mudou; suíte inteira passando. |
| **Juiz** | **900** | **Aprovada para conferência.** Pendência: o dono sentir a data e as setas no telefone. |
