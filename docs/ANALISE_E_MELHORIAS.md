# NunoForex SMC Lab v4: o que mudou e como ler o painel

## 1. Correções da v4 (a partir dos testes em replay)

| Problema observado | Causa no código | Correção |
|---|---|---|
| O RETESTE entrava no **fecho** de uma vela de rejeição, depois do toque | A lógica esperava por um fecho acima do nível e entrava a mercado | **Ordem limite no nível quebrado**, colocada na vela da quebra (ou numa das 3 seguintes se nessa vela já houver OB/FVG). Enche no toque. Stop a X ATR do outro lado do nível |
| Quase não apareciam OB | (1) Só se desenhava a OB que gerava ordem e passava os filtros. (2) **Qualquer sinal novo substituía a ordem OB pendente** antes de ela encher (as caixas "substituída") | Todas as OB / FVG / níveis que cumprem a definição são marcados. A ordem pendente **mantém-se**: só um sinal contrário a substitui (configurável em ④) |
| As zonas ficavam no gráfico para sempre | — | Cada zona fica projetada **3 h à frente do preço** e desaparece ao fim de **48 velas** ou quando o preço fecha do outro lado (configurável em ⑦) |
| Faltava ver os TP/SL atingidos | — | **Bolinha amarela** no preço de saída com o nome (TP1…TP4, SL, BE, TRAIL, HORA), os pips e o valor |
| Só 1 alvo | — | **Até 4 TP** com a % a fechar em cada um (por defeito 1 TP a 2R). Com 2+ TP, o stop pode ir para a entrada depois do TP1 |
| A tabela não aparecia | Não consegui confirmar a causa sem o TradingView. A suspeita é o `merge` / `clear` repetido a cada atualização, a parte mais frágil | Tabela reescrita sem `merge` nem `clear`, com as confluências **ao vivo** |

**Marcadores "+16 / −16" e "TP −16":** não são do script, são os marcadores de trades do próprio TradingView (a quantidade de cada ordem). Para os desligar: *Definições do indicador → Estilo → desmarcar "Negociações no gráfico"* (Trades on chart). Ficam as nossas caixas e bolinhas.

## 2. Painel "Confluências agora"

Para **o preço atual**, o painel indica se cada fator favorece uma **compra** ou uma **venda**:

| Linha | O que mede | Compra ✔ | Venda ✔ |
|---|---|---|---|
| Estrutura HTF (4H) | Último BOS no timeframe superior | alta | baixa |
| Último BOS (gráfico) | Direção da última quebra de estrutura no teu timeframe | alta | baixa |
| Tendência D1 | Fecho de ontem vs EMA 10 diária | alta | baixa |
| Premium / Discount | Posição do preço no último swing | discount (< 50%) | premium (> 50%) |
| Liquidez varrida | SSL varrida (à espera de CHoCH para cima) / BSL varrida | SSL | BSL |
| Preço numa zona | O preço está dentro de uma OB / FVG ativa | zona de compra | zona de venda |
| Sessão | Killzone de Londres ou NY | ambos | ambos |
| Notícias | Fora das janelas de notícias | ambos | ambos |
| Volatilidade | ATR dentro do percentil definido | ambos | ambos |
| **A favor** | Quantos dos 9 pontos favorecem cada lado | | |

Em baixo, o painel mostra também:
- **Liquidez acima / abaixo:** o swing ou PDH/PDL mais próximo, com a distância em $ e em ATR. São os alvos naturais e os obstáculos.
- **Ordem:** a ordem atual (pendente, aberta com o R ao vivo e o tipo de stop, fechada ou cancelada com o motivo), com entrada, stop, risco e os TP (✔ nos já atingidos).
- **Hoje:** trades do dia, PnL e se o dia está bloqueado.

O painel *Resultados por setup* (trades, % ganhas, PF, lucro e R por trade) continua disponível em *⑦ Visual → Painel*.

## 3. Prioridade dos setups

Na mesma quebra de estrutura, a prioridade é OB > SWEEP > FVG > RETESTE. Com uma ordem pendente no mesmo sentido, os sinais seguintes são ignorados. Por isso, com todos os setups ligados, o RETESTE só entra quando a quebra não deixou OB/FVG válidos. **Para medir um setup, liga só esse.**

## 4. Método de teste

1. Um setup de cada vez, M15 e M5, pelo menos 2 anos. Descarta setups com menos de 30 trades.
2. Para os que ficarem, liga um filtro de cada vez (killzone, estrutura HTF, P/D, volatilidade) e compara o R/trade no painel *Resultados por setup*.
3. Saídas: 1 TP a 2R contra 2 TP (50% a 1R + resto a 3R com BE) contra trailing.
4. Walk-forward: otimiza em 2022–2024 e valida em 2025–2026 sem mexer em nada.
5. Forward test em demo pelos alertas JSON antes de dinheiro real.

Para resultados honestos, define o *slippage* nas Propriedades (20–30 ticks no XAUUSD da OANDA) e ativa o *Bar Magnifier* se a tua conta o permitir.
