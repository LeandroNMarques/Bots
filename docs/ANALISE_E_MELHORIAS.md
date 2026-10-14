# NunoForex SMC Lab v8: o que mudou e como usar

## v9: gráfico limpo e painel com sessões

- **No máximo 3 POI por lado** (configurável), os mais importantes e mais recentes: OB e sweep+FVG primeiro, depois FVG/reteste de um BOS, depois os restantes FVG. As zonas que saem são apagadas e não dão entrada; um POI que já está "A TESTAR" nunca é apagado. Liquidity sweeps: só os 2 mais recentes.
- **Painel de 4 colunas** com as sessões no topo (hora local de cada praça; a sessão aberta a verde), a nota de compra/venda, o contexto em pares, o POI mais próximo de cada lado e a ordem.

## v8: todas as zonas SMC como POI e painel compacto

- **Todas as OB e todos os FVG são POI**, incluindo as OB de continuação nos pullbacks (sem sweep). Quando o preço lá chega com confirmação (nota mínima, vela de reação, discount/premium), **dão entrada** como qualquer outro POI. Com "OB: exigir sweep" ligado, as OB sem sweep ficam só marcadas.
- **POI bloqueado já não se perde:** se um filtro impedir a entrada (ex.: já há uma posição aberta), o POI continua ativo até ao fim da janela de confirmação e pode entrar numa vela seguinte.
- **Liquidity sweeps marcados** (linha + "SSL/BSL sweep"); desaparecem com a validade das zonas.
- **Painel compacto** com relógio de sessões (Sydney, Tóquio, Londres, Nova Iorque; ▼ = hora atual, ● = sessão ativa), com toda a informação da v7.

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

## 5. Pontos de interesse (POI): v7

Cada **OB, FVG, sweep + FVG e nível quebrado** que cumpre a definição passa a ser um **POI**, com entrada (borda, 50% ou auto), stop e direção próprios. Fica ativo até expirar (48 velas), ser invalidado (fecho do outro lado) ou ser usado.

**Modo POI** (*② Modo de entrada nas zonas*, ligado por defeito):
1. Não há ordem limite quando a zona nasce. O POI fica **monitorizado**.
2. Quando o preço chega à **entrada** do POI, este passa a **"A TESTAR"**.
3. Durante as **N velas seguintes** (por defeito 3), em cada fecho, avalia a **confluência desse momento** (os 12 pontos, com o P/D medido na entrada do POI).
4. Se a nota for **≥ mínimo** (por defeito **A ou melhor**), a entrada também tiver de ficar em discount/premium do impulso, e houver **vela de reação** (fecho de volta acima da entrada nas compras), **entra a mercado no fecho**. Usa o stop do POI e os TP, filtros e risco já definidos.
5. **Sinal visível:** rótulo **★ ENTRADA A+/A** com o setup e os pontos, mais o **fundo da vela destacado** a amarelo. Também segue o alerta JSON `entry`.
6. Se a confluência for forte mas um **filtro bloquear** (horário, tendência, notícias, posição aberta…), aparece um rótulo cinzento **"POI … bloqueado: motivo"**.

O modo antigo ("Ordem limite logo no sinal") continua disponível. Compara os dois no backtest.

**No painel**, a secção **PONTOS DE INTERESSE** mostra os 4 POI mais próximos do preço:
- setup e direção;
- faixa de preço;
- estado: "a X pips", "no POI" ou "A TESTAR";
- a **nota que teriam se o preço chegasse lá agora**.

A linha fica **destacada a amarelo** quando o POI já cumpre a nota mínima, ou seja, é candidato a entrada.

## 6. Painel de confluências e nota da entrada

O painel é **compacto** (2 colunas): nota de compra/venda, os POI ativos e as confluências. Os resultados por setup foram retirados. Posição e tamanho do texto configuráveis em *⑦ Visual*.

**No topo, a nota para COMPRA e para VENDA** (fundo verde/vermelho forte = A+, médio = A, cinzento = B/C), com os pontos a favor (x/12).

| Ponto (1 cada) | A favor da compra | A favor da venda |
|---|---|---|
| HTF (4H) | estrutura em alta | estrutura em baixa |
| Estrutura do gráfico | último BOS/CHoCH para cima | para baixo |
| D1 (EMA 10) | alta | baixa |
| EMA 50 / 200 | alinhadas, preço acima | alinhadas, preço abaixo |
| RSI 14 | > 50 | < 50 |
| Premium / Discount (dealing range) | discount | premium |
| OTE (62–79% de retração) | 21–38% do range | 62–79% do range |
| Liquidez varrida (últimas N velas) | SSL | BSL |
| Zona | preço / entrada numa OB ou FVG de compra | de venda |
| Killzone (Londres 02–05h, NY 07–10h NY) | ✔ | ✔ |
| Fora das janelas de notícias | ✔ | ✔ |
| Volatilidade normal (percentil do ATR) | ✔ | ✔ |

| Nota | Regra |
|---|---|
| **A+** | ≥ 10 pontos **com HTF e Premium/Discount a favor** |
| **A** | ≥ 8 pontos com HTF ou D1 a favor |
| **B** | ≥ 6 pontos |
| **C** | Restantes |

Em baixo: sessão, notícias, ATR em pips, distância em pips à liquidez acima/abaixo e a ordem atual.

**No gráfico:** cada ordem leva a nota no rótulo ("OB ▲ limite · A+ (11/12)"), e as A+ têm uma **★ A+** amarela na vela do sinal.

**Filtro:** *③ → Qualidade mínima da entrada* (Todas / B / A / Só A+). Testa "A ou melhor" e "Só A+" contra "Todas" em cada setup.

**Painel que só aparecia no ouro/prata (corrigido na v6.1):** o painel era desenhado só na vela em formação, que a estratégia não calcula até fechar. Em tempo real (EURUSD no teu print) nada aparecia; em replay (ouro) aparecia. Agora é desenhado também na última vela fechada.

## 7. Prioridade e uma ordem de cada vez

No modo POI, entra o primeiro POI que cumprir as condições, e só há uma posição de cada vez. No modo limite, a prioridade na mesma quebra é OB > SWEEP > FVG > RETESTE; com uma ordem pendente no mesmo sentido, os sinais seguintes são ignorados, e um sinal contrário substitui-a. **Para medir um setup, liga só esse.**

## 8. Método de teste

1. Compara o modo **POI** com o modo **limite no sinal**, e o POI com mínimo "A ou melhor" contra "Só A+".
2. Em cada ativo, um setup de cada vez, M15 e M5, pelo menos 2 anos, **com a comissão e o slippage reais do ativo nas Propriedades**.
3. Compara "Só negociar zonas em discount do impulso" ligado e desligado, e a entrada Auto contra a borda.
4. Liga um filtro de cada vez (killzone, estrutura HTF, P/D) e compara o R/trade.
5. Saídas: 1 TP a 2R contra 2 TP (50% a 1R + resto a 3R com BE).
6. Walk-forward: otimiza em 2022–2024 e valida em 2025–2026 sem mexer.
7. Forward test em demo pelos alertas JSON.
