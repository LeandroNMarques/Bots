# NunoForex SMC Lab v5: o que mudou e como usar

## 1. Respostas diretas

**Os FVG são entre velas da mesma cor?** Não. Um FVG tem 3 velas. O gap fica entre o **pavio da 1.ª vela** e o **pavio da 3.ª vela**: na compra, o mínimo da 3.ª acima do máximo da 1.ª; na venda, o espelho. **A cor das velas 1 e 3 é indiferente.** O que conta é a **vela do meio**, que tem de ser uma vela de deslocamento no sentido do movimento. A v4 não verificava isto; a v5 verifica (opção "FVG: vela do meio no sentido do movimento", ligada por defeito). O 50% de um FVG chama-se *consequent encroachment* (CE). [LuxAlgo: Fair Value Gap](https://www.luxalgo.com/library/concept/fair-value-gap/) · [LuxAlgo: Consequent Encroachment](https://www.luxalgo.com/library/concept/consequent-encroachment.md) · [TradeZella: conceitos ICT](https://www.tradezella.com/learning-items/key-ict-concepts)

**OB largas:** o 50% de uma OB chama-se *mean threshold* e é a entrada usada quando a OB é grande ([ICT Order Block Pro](https://www.tradingview.com/script/oObsuObl-ICT-Order-Block-Pro/)). A v5 tem o modo **"Auto: 50% se a OB for larga"** (por defeito): OB com 1 ATR ou mais entra a 50%, OB fina entra na borda. Também há "Borda" e "50%" fixos, e o mesmo para o FVG (borda / CE / auto).

**O −223 545 (−2235 R) no EURUSD** era **custo**, não a estratégia. A comissão estava fixa em 0.175 por contrato (valor do ouro). No EURUSD, 1% de risco com 3 pips de stop dá cerca de 333 000 unidades, e 333 000 × 0.175 × 2 dá mais de 100 000 por trade. Corrigido: o script vem com comissão 0 e **defines o custo de cada ativo nas Propriedades**. O teste `test_qty_and_old_commission_bug` reproduz este cálculo.

## 2. Erros de conceito SMC corrigidos ("entradas fora dos sítios")

| # | Erro | Efeito | Correção v5 |
|---|---|---|---|
| 1 | FVG aceite com qualquer vela do meio | FVG "falsos" em velas de indecisão, entradas em zonas sem deslocamento | Vela do meio tem de fechar no sentido do movimento |
| 2 | Zonas negociadas em qualquer ponto do impulso | Compras em FVG no topo do impulso (em premium), muitas vezes a meio do movimento | A entrada tem de ficar em **discount do impulso que criou a zona** (premium nas vendas). É a regra base de ICT/SMC |
| 3 | Premium/Discount medido entre o último swing alto e o último swing baixo | Depois de um BOS, o "último swing alto" fica abaixo do preço e o 50% fica sem sentido | Medido no **dealing range**: do extremo do impulso que fez o último BOS até ao extremo atual, alargando com novos máximos e mínimos |
| 4 | OB larga: entrada na borda | Stop enorme ou entrada cedo demais | Entrada Auto a 50% (mean threshold) |
| 5 | OB com mais de 2 ATR usava só o corpo, regra arbitrária | Zonas cortadas | Removido; a OB larga é tratada pelo modo Auto |
| 6 | Zona tocada continuava igual | Não se via que a zona já tinha sido usada | Zona **mitigada** fica esbatida (o trade só usa o 1.º toque) |
| 7 | Comissão e quantidade fixas do ouro | Resultados absurdos noutros ativos, cripto sempre recusada | Comissão 0, pip e passo de quantidade automáticos |

## 3. Multi-ativo

- **Pip automático:** forex = 10 ticks (EURUSD 0.0001, USDJPY 0.01), ouro 0.1, prata 0.01, outros 1 tick. Pode ser definido à mão.
- **Quantidade:** passo automático (cripto 0.0001, resto 1 unidade).
- **Custos:** comissão e slippage nas Propriedades, por ativo.
- **Horários:** as killzones de Londres/NY e as notícias dos EUA servem para ouro, forex, índices dos EUA e cripto. O ASIA foi pensado para o ouro; noutros ativos, mede antes de o usar.

## 4. No gráfico

- **Coluna Premium / Discount** à frente do preço: a vermelho em cima o PREMIUM ("procurar vendas"), a verde em baixo o DISCOUNT ("procurar compras"), e a linha branca do equilíbrio a 50%. Mostra o dealing range atual com os preços dos extremos.
- **Zonas** OB / FVG / sweep + FVG / nível quebrado: projetadas 3 h à frente, esbatidas depois de tocadas, e apagadas ao fim de 48 velas ou quando o preço fecha do outro lado.
- **Caixas risco/alvo** de cada ordem (cinzentas se canceladas) e **bolinha amarela** em cada TP/SL com pips e valor.

## 5. Painel de confluências (canto superior direito)

| Ponto | Compra ✔ | Venda ✔ |
|---|---|---|
| Estrutura HTF (4H) | alta | baixa |
| Último BOS do gráfico | alta | baixa |
| Tendência D1 (EMA 10) | alta | baixa |
| EMA 50 / 200 alinhadas, preço do lado certo | alta | baixa |
| Premium / Discount (dealing range) | discount | premium |
| Liquidez varrida | SSL | BSL |
| Preço numa zona ativa | zona de compra | zona de venda |
| Sessão (killzone) | ✔ | ✔ |
| Fora das janelas de notícias | ✔ | ✔ |
| Volatilidade normal | ✔ | ✔ |

**CONVERGÊNCIA:** pontos a favor de cada lado (x/10) e a leitura:

| Leitura | Condição |
|---|---|
| **COMPRAS / VENDAS de alta qualidade** | ≥ 7 pontos e pelo menos 3 de vantagem sobre o outro lado |
| **inclinação compradora / vendedora** | ≥ 5 pontos e mais do que o outro lado |
| **sem convergência · esperar** | Nenhuma das anteriores |

Por baixo: liquidez acima/abaixo (em pips e em ATR), a ordem atual com R ao vivo, os TP (✔ nos atingidos) e o dia.

Os **resultados por setup** estão agora numa tabela separada, no canto inferior direito. Liga-os em *⑦ Visual*.

## 6. Prioridade e uma ordem de cada vez

Na mesma quebra, a prioridade é OB > SWEEP > FVG > RETESTE. Com uma ordem pendente no mesmo sentido, os sinais seguintes são ignorados; um sinal contrário substitui-a. **Para medir um setup, liga só esse.**

## 7. Método de teste

1. Em cada ativo, um setup de cada vez, M15 e M5, pelo menos 2 anos, **com a comissão e o slippage reais do ativo nas Propriedades**.
2. Compara "Só negociar zonas em discount do impulso" ligado e desligado, e a entrada Auto contra a borda.
3. Liga um filtro de cada vez (killzone, estrutura HTF, P/D) e compara o R/trade.
4. Saídas: 1 TP a 2R contra 2 TP (50% a 1R + resto a 3R com BE).
5. Walk-forward: otimiza em 2022–2024 e valida em 2025–2026 sem mexer.
6. Forward test em demo pelos alertas JSON.
