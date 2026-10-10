# NunoForex SMC Lab: análise da v1 e o que muda na v2

## 1. Diagnóstico da v1

### O que está bem feito (mantém-se)
- **Sem repaint.** Os pivots só entram quando estão confirmados (`ta.pivothigh/low` com atraso de `L` velas). Os dados diários usam `[1]` com `lookahead_on`, a forma correta de evitar o look-ahead.
- **Simetria perfeita compra/venda.** O lado de venda corre a mesma lógica sobre preços espelhados, por isso não há regras "quase iguais" que divergem.
- **Setups isolados por interruptor.** Cada setup pode ser medido sozinho, o que é a base de qualquer processo de seleção.
- **Entradas limite com invalidação e validade.** Isto é realista em SMC: a ordem fica à espera do regresso à zona e cai se a zona for violada.

### Problemas e limitações encontrados

| # | Problema | Impacto | Solução na v2 |
|---|----------|---------|---------------|
| 1 | Quando compra e venda dão sinal na mesma vela, **ganha sempre a compra** | Enviesa os resultados para o lado comprador | Desempate pelo viés de estrutura HTF |
| 2 | O "break-even" move o stop para o **preço planeado** (`tE`), não para o preço real de execução | Erro quando a execução é melhor ou pior do que a planeada | Usa `strategy.position_avg_price` |
| 3 | IDs de trade repetidos (`"OB C"`) | Impossível calcular o R de cada trade e juntar trades a features | ID único: `OB C #123` |
| 4 | Quantidade mínima forçada a 1 | Com stops largos, **arrisca mais do que o % definido** | O trade é recusado se o risco pedir menos de 1 passo de quantidade (passo configurável) |
| 5 | Alerta só na entrada e em texto livre | Um bot **não consegue espelhar** a estratégia: não sabe quando a limite expira ou é invalidada, nem quando o stop vai para BE | Alertas JSON com eventos `entry`, `cancel`, `move_sl`, `tp1`, `close` e `closed` |
| 6 | Nenhuma gestão de risco ao nível da conta | Dias maus sem travão | Máx. trades/dia, perda máx. diária e paragem após N perdas seguidas |
| 7 | Sem proteção de calendário | O ouro é muito sensível a CPI, NFP e FOMC, e ao fecho de sexta | Janelas de notícias configuráveis e regra de sexta |
| 8 | Saídas só com TP fixo, SL fixo e BE opcional | Deixa dinheiro na mesa em tendência e não reduz o risco cedo | Parcial no TP1, BE depois do TP1, trailing por ATR ou estrutura, fecho por tempo |
| 9 | Números mágicos no código (`minRisk 0.3`, `maxRisk 6`, `tolEq 0.25`, `Li 3`, FVG 0.2 ATR, OB 2 ATR) | Não dá para otimizar | Todos passaram a inputs |
| 10 | Sem qualidade do sinal: todos os sinais valem o mesmo | Não dá para filtrar os melhores nem treinar uma IA | Score de confluência 0–100 e features exportáveis |
| 11 | Sem separação in-sample / out-of-sample | Risco alto de *overfitting* | Janela de datas para as entradas (walk-forward) |
| 12 | O painel só mostra dinheiro por setup | Não mostra a expectativa | R médio, linha TOTAL, max drawdown, estado do dia e viés |

### Notas de trader sobre a v1
- O **OB** com FVG e sweep obrigatórios é o setup mais "puro" de SMC. Costuma ter poucos trades mas boa expectativa. Vale a pena testá-lo com o score mínimo e com a killzone.
- **DUPLO, OCO e TRIANGULO** são entradas a mercado no fecho da quebra. No ouro há muitas quebras falsas. O deslocamento (vela de quebra com corpo ≥ 1.2 ATR) é o filtro natural para eles.
- O **ASIA** não tem stop mínimo nem máximo (mantido como na v1, de propósito). Em M5 o range asiático pode valer mais de 6 ATR e seria sempre recusado.
- **Spread e slippage:** a comissão de 0.175 por contrato modela parte do spread. Para resultados honestos, define também o *slippage* nas Propriedades da estratégia (por exemplo 20–30 ticks no XAUUSD da OANDA, onde o tick é 0.01) e ativa o *Bar Magnifier* se a tua conta o permitir. Assim a ordem SL/TP dentro da mesma vela fica correta.

## 2. O que a v2 acrescenta

### 2.1 Contexto e qualidade do sinal
- **Viés HTF (estrutura):** no timeframe escolhido (4H por omissão), o viés vale +1 depois de um fecho acima do último swing alto e −1 depois de um fecho abaixo do último swing baixo. Lê a vela HTF anterior, por isso não há repaint. Pode ser usado como filtro de tendência ("Estrutura HTF (BOS)").
- **Score de confluência (0–100):**

| Componente | Pontos |
|---|---|
| Viés HTF a favor | 25 |
| EMA 10 diária a favor | 10 |
| Dentro de killzone (Londres 02–05h / NY 07–10h, hora de NY) | 15 |
| Premium/Discount do lado certo do último swing | 15 |
| Houve sweep de liquidez (OB/FVG com sweep, SWEEP, duplo com 2.º fundo mais baixo, OCO) | 15 |
| Deslocamento (corpo ≥ X × ATR no impulso ou na vela de entrada) | 10 |
| Volatilidade normal (percentil do ATR entre o mínimo e o máximo) | 10 |

  O score aparece no comentário de cada trade (`OB S70`), por isso a Lista de Trades exportada já traz o score.
- **Filtros novos:** volatilidade (percentil do ATR), deslocamento obrigatório e score mínimo.

### 2.2 Proteções
- Janela de datas para as entradas (in-sample / out-of-sample).
- Duas janelas diárias de notícias (por omissão 08:15–08:45 e 09:45–10:15 de NY, onde caem CPI, NFP e ISM).
- Sexta-feira: sem entradas depois das 12h de NY e fecho de tudo às 16h de NY.
- Limites diários: máximo de trades, perda máxima em % e N perdas seguidas. Quando um limite é atingido, a ordem pendente também é cancelada.

### 2.3 Gestão do trade
- **Parcial no TP1** (por exemplo 50% a 1R), com o resto a correr para o alvo. Opcionalmente o stop vai para a entrada depois do TP1.
- **BE ao atingir X R** (como na v1, mas agora com o preço real de entrada).
- **Trailing:** por ATR (fecho − k×ATR) ou por estrutura (último swing interno ± margem). Só ativa a partir de N R.
- **Fecho por tempo:** um trade que não anda em N velas é fechado.

### 2.4 Pronto para a IA
- **Alertas JSON** com contrato fixo, descritos em [`docs/BOT_INTEGRACAO.md`](BOT_INTEGRACAO.md) e [`bot/alert_schema.json`](../bot/alert_schema.json).
- **Features por vela** na Janela de Dados (`f_*`), exportáveis com *Exportar dados do gráfico*. Incluem o motivo de recusa (`f_block`), que permite medir o efeito de cada filtro.
- **Espaço de parâmetros** com os títulos exatos dos inputs em [`bot/param_space.json`](../bot/param_space.json), para o otimizador mexer nos inputs.

## 3. Como testar (método)

1. **Linha de base:** carrega a v2 com as definições de origem. Deve ficar muito perto da v1 (as diferenças vêm dos pontos 1, 2 e 4 da tabela).
2. **Setup a setup:** liga um setup de cada vez, em M15 e M5, com pelo menos 2 anos de dados. Anota trades, PF, R médio e DD. **Descarta qualquer setup com menos de 30 trades**: a amostra é pequena demais para concluir alguma coisa.
3. **Filtros um a um:** para os setups que sobrarem, mede o efeito de cada filtro isolado (killzone, HTF, PD, score ≥ 50/60/70, volatilidade).
4. **Saídas:** compara TP fixo 2R, parcial 50% a 1R + BE, e trailing ATR a partir de 1.5R.
5. **Walk-forward:** otimiza com a janela de datas em, por exemplo, 2022–2024 e valida em 2025–2026 sem mexer em nada. Se o PF fora da amostra cair mais de 30–40%, o resultado está sobre-ajustado.
6. **Forward test:** alertas JSON para uma conta demo durante 4–8 semanas antes de qualquer dinheiro real.

> Nenhum indicador garante rentabilidade. O objetivo da v2 é medir com honestidade quais setups e filtros têm vantagem estatística no ouro e entregar ao bot dados e eventos suficientes para operar e aprender sem enganar o backtest.
