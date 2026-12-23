# Build 40 · revisão 20 · área de toque maior, desenho igual

**Aprovada na auditoria interna para conferência do coordenador.** 12 dos 13 alvos chegaram a 44 × 44 px de toque ou mais. O outro, "Próximo dia", fica com 36 de largura em ecrãs até 390 px, porque encontra a borda do ecrã.

- Ramo `codex/build40-revisao-20` de `financas-na-estrada-novo`, a partir da revisão 19 (`0ff9803`).
- Executado pelo Cláudio.
- Só o cliente muda: não há SQL nem Edge Function. A mudança é só de estilo (fim do [app.css](app.css)).
- Versão 40 · revisão 20, cache `40.20`.

[Saída dos testes](TESTES-REVISAO-20.txt) · Testes: [revisao20.py](tests/revisao20.py), [medição das áreas](tests/medir20.py)

## Antes e depois, alvo a alvo

Medidas em px, num ecrã de 390. O toque mede-se perguntando ao navegador quem responde em cada ponto. O desenho é o mesmo nas duas revisões.

| Prioridade | Alvo | Desenho | Toque na 19 | Toque na 20 |
| --- | --- | --- | --- | --- |
| 1 | Dia anterior | 26 × 42 | 26 × 42 | **44 × 56** |
| 1 | Próximo dia | 26 × 42 | 26 × 42 | **36 × 56** (exceção) |
| 2 | Confirmar (banco) | 88 × 40 | 88 × 40 | **88 × 44** |
| 2 | Ignorar (banco) | 71 × 40 | 72 × 40 | **72 × 44** |
| 3 | + Conta | 69 × 35 | 69 × 35 | **69 × 44** |
| 3 | + Investimento | 113 × 35 | 113 × 35 | **113 × 44** |
| 3 | + Cartão | 74 × 35 | 74 × 35 | **74 × 44** |
| 3 | + Conta fixa | 94 × 35 | 94 × 35 | **95 × 44** |
| 4 | Marcar como paga | 165 × 40 | 166 × 40 | **166 × 44** |
| 5 | Ver gastos | 86 × 42 | 86 × 42 | **86 × 46** |
| 5 | Pagar no banco | 118 × 42 | 118 × 42 | **118 × 46** |
| 5 | Editar (cartão) | 57 × 42 | 58 × 42 | **58 × 46** |
| 5 | Editar (conta fixa) | 57 × 42 | 58 × 42 | **58 × 46** |

A meta também foi medida em 320, 360, 430, 768 e 1.280 px. A única exceção é a da tabela.

## Como foi feito

Cada alvo ganhou uma camada invisível que só recebe toques. É o mesmo que o + das fontes já fazia no aplicativo.

- **Setas do dia:** crescem só para fora, porque a data está colada por dentro e abre outra coisa.
- **Os restantes:** crescem só em altura, porque já tinham largura.

### A exceção: "Próximo dia"

Até 390 px, a seta da direita está a 10 px da borda do ecrã e encostada à data. Não há mais espaço sem mexer no desenho nem invadir a data. A altura extra compensa: a área total passou de 1.092 para 2.016 px², mais do que um quadrado de 44 × 44. A partir de 391 px, ela chega aos 44.

### Confirmar e Ignorar

- **Só cresceram em altura.** Os 6 px entre eles não têm dono, como na 19.
- **Com o dedo é diferente, e já era.** O Chrome puxa um toque no vazio para o alvo mais próximo. Medi com toques reais, ponto a ponto: a fronteira fica a meio do espaço nas duas revisões. Do lado de um botão nunca responde o outro, também na altura nova.
- **Limite:** um dedo que caia exatamente a meio continua a acionar um dos dois. Só afastar os botões resolveria, e isso muda o desenho.

## A fronteira: o visível é o mesmo (VERIFICADO)

| Prova contra a 19 | Resultado |
| --- | --- |
| Posição, tamanho e texto de 32.768 elementos, em 120 cenas | 0 diferenças |
| 123 fotos, pixel a pixel (399 milhões de pixels), das telas inteiras e de cada alvo com o foco do teclado | 0 pixels diferentes |
| 6 fotos do Perfil | só muda a linha "revisão 19" para "revisão 20" |

As fotos apanharam duas mudanças que as posições não viam, só com teclado. Corrigi as duas antes de entregar:

- o contorno de foco da seta passava por cima da primeira letra da data;
- o contorno de "Pagar no banco" crescia com a área nova.

## Testes

- `tests/revisao20.py`, em fontes e minificado:
  - área de cada alvo em 6 larguras;
  - nenhum botão, ligação ou campo das três telas perdeu área, em 2 perfis e 6 larguras, e não há rolagem lateral;
  - a fronteira de Confirmar e Ignorar, medida e com toques reais;
  - toques reais fora do desenho caem na ação certa; "Próximo dia" continua desligado quando é hoje.
- Na 19, os 13 alvos falham a meta de 44 × 44.
- `npm test` com código 0, incluindo o teste SQL da revisão 14 num Postgres real.
- SHA-256 do `app.min.js` entregue e testado por HTTP: `c7251bbe33f803a29b3ee653da38ae64bba1fd1468d63c816cad0b4b2ead01d9`.

## O que ficou de fora

Não estavam na lista da missão, por isso não lhes toquei. Todos têm largura, falta-lhes altura:

| Tela | Alvos abaixo de 44 px |
| --- | --- |
| Hoje | Gerenciar, Ver todos e Detalhes (35), Detalhes da semana (37), Já paguei (40), a data (42) |
| Metas | Editar meta (40) |
| Recordes | Recordes de cada ano (39 a 40), Ajustar recordes guardados (40) |
| Perfil | Nova fonte (35), Produto e custo unitário (40), Apagar todos os dados (40) |

Recebem o mesmo tratamento num ajuste pequeno, se o Mestre quiser. Em "Apagar todos os dados" eu não mexeria: é destrutivo.

## Limites declarados

- **Não há telefone aqui.** Os toques são os do Chrome em modo de telefone.
- **Ao tocar, o Android pode mostrar um realce por um instante.** Ele pode seguir a área nova e não o desenho. Não consigo medir isso daqui.

## Auditoria

Fiz quatro críticas, uma por ângulo, e um julgamento final. Régua de 0 a 1.000, com corte de 700. **As notas são a minha própria avaliação técnica, não uma revisão independente.**

| Crítica | Nota | Evidências e limites |
| --- | ---: | --- |
| O que o dono pediu | 880 | 12 de 13 alvos na meta. "Próximo dia" fica com 36 de largura até 390 px, com a razão medida. |
| A fronteira do visível | 950 | Zero diferenças em posições e em pixels, incluindo com o foco do teclado. |
| Segurança do toque | 880 | Nenhum vizinho perdeu área; Confirmar e Ignorar divididos a meio. O toque exatamente a meio continua ambíguo, como já era. |
| Preservação e regressão | 890 | Só estilo; nenhuma ação mudou; suíte inteira passando. |
| **Juiz** | **890** | **Aprovada para conferência.** Pendência: o dono sentir as setas do dia no telefone. |
