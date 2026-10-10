# NunoForex SMC Lab v3: erros corrigidos e como ler a checklist

## 1. Erros encontrados (v1 e v2) e corrigidos na v3

| # | Erro | O que se via no gráfico | Correção |
|---|------|-------------------------|----------|
| 1 | Os padrões (duplo, OCO, triângulo) eram **desenhados quando se formavam**, sem olhar para o interruptor do setup nem para os filtros | Linhas de triângulo/OCO com o setup desligado; padrões que nunca deram trade | Só se desenha a ordem que foi aceite. OCO e TRIANGULO foram removidos |
| 2 | As zonas OB/FVG eram desenhadas mesmo quando o sinal era **recusado pelos filtros** | Zonas por todo o lado sem trade correspondente | Mesma correção: zona desenhada só quando a ordem é enviada |
| 3 | Horário, notícias, sexta e tendência só eram verificados **no momento do sinal**. A ordem limite ficava até 30 velas à espera e **enchia fora da killzone**, dentro de notícias, contra a tendência, etc. | "O filtro não funciona": trades fora da sessão escolhida | A ordem pendente é reavaliada em cada vela e cancelada (evento `cancel`, caixa cinzenta) quando um filtro deixa de se cumprir |
| 4 | O horário era lido na **abertura** da vela, mas a ordem é executada no **fecho** | Entradas uma vela fora da sessão nas fronteiras | Os filtros usam a hora do fecho da vela |
| 5 | Os triângulos de sinal marcavam a vela do sinal, mesmo quando a limite nunca encheu | Setas sem trade | Cada ordem tem caixa de risco (entrada→stop) e de alvo (entrada→TP), que acompanham o trade até fechar ou ficam cinzentas se a ordem foi cancelada |
| 6 | No OB, o stop ficava no mínimo da vela do OB mesmo quando o mínimo da perna (o sweep) era mais baixo | Stops dentro do pavio do sweep | Stop abaixo do mínimo da perna (acima do máximo, nas vendas) |

Também ficaram corrigidos os erros já identificados na v2: desempate compra/venda pela estrutura HTF, break-even no preço real de execução, e trades recusados quando arriscariam mais do que o % definido.

## 2. Setups que ficam

OB, FVG, RETESTE, SWEEP, DUPLO e ASIA. O score de 0–100 foi removido e foi substituído pela checklist.

## 3. A checklist da entrada (painel)

O painel mostra a **última ordem** com os dados do momento do sinal, mais o estado ao vivo:

| Linha | O que mostra | ✔ quando |
|---|---|---|
| Estado | PENDENTE (com a distância do preço à entrada), ABERTA (R atual e tipo de stop: SL/BE/TRAIL), FECHADA ±R, CANCELADA (motivo) | Aberta ou fechada a ganhar |
| Entrada | Preço e tipo (limite / mercado) | — |
| Stop | Preço, risco em $ e em ATR | Entre 0.5 e 3 ATR (menos é ruído, mais é stop largo) |
| Alvo | Preço e R:R | — |
| Liquidez oposta | Swing ou PDH/PDL mais próximo **entre a entrada e o alvo**, em R | Não há obstáculo antes do alvo |
| Estrutura HTF | Direção da estrutura no timeframe superior | A favor do trade |
| Tendência D1 | EMA 10 diária | A favor do trade |
| Sessão | Killzone Londres/NY, Londres/NY, Ásia, tarde | Dentro de killzone (· fora da killzone mas em Londres/NY) |
| Premium / Discount | Posição da entrada no último swing | Compra em discount, venda em premium |
| Liquidez varrida antes | Houve sweep antes do impulso | Sim |
| Deslocamento | Maior corpo do impulso em ATR | ≥ mínimo definido |
| Volatilidade | ATR em $ e percentil | Dentro do intervalo definido |
| Notícias | Se a entrada caiu numa janela | Fora das janelas |
| Histórico do setup | Trades, % ganhas, PF e R/trade deste setup neste backtest | R/trade > 0 com ≥ 30 trades (· amostra pequena) |
| Hoje | Trades e PnL do dia, bloqueio | — |

**Como usar:** as linhas que mais pesam numa entrada SMC são a **liquidez oposta** (há espaço até ao alvo?), a **estrutura HTF** e o **sweep**. Uma entrada com ✘ nestas três raramente compensa. O passo seguinte é confirmar isto com os números: corre o backtest com o filtro correspondente ligado e desligado, e compara o R/trade no painel *Resultados por setup* (escolhe-o em *⑦ Visual → Painel*).

## 4. Método de teste

1. Um setup de cada vez, M15 e M5, pelo menos 2 anos. Descarta setups com menos de 30 trades.
2. Para os que ficarem, liga um filtro de cada vez (killzone, estrutura HTF, P/D, volatilidade, deslocamento obrigatório) e compara o R/trade.
3. Saídas: TP fixo 2R contra parcial 50% a 1R com BE, contra trailing ATR a partir de 1.5R.
4. Walk-forward: otimiza com a janela de datas em 2022–2024 e valida em 2025–2026 sem mexer em nada.
5. Forward test em demo pelos alertas JSON antes de dinheiro real.

Para resultados honestos, define o *slippage* nas Propriedades (20–30 ticks no XAUUSD da OANDA) e ativa o *Bar Magnifier* se a tua conta o permitir.
