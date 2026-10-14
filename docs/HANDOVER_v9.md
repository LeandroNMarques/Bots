# Handover: NunoForex SMC Lab v9

**Data:** 14/10/2026 · **Branch:** `claude/smc-gold-trading-indicator-24szce` · **PR:** [LeandroNMarques/Bots#1](https://github.com/LeandroNMarques/Bots/pull/1)
**Ficheiro principal:** `tradingview/NunoForex_SMC_Lab_v9.pine` (Pine Script v6, `strategy()`, 1367 linhas, multi-ativo; desenhado para XAUUSD M15/M5)

---

## 1. Estado atual: ler primeiro

| Item | Estado |
|---|---|
| Sintaxe Pine | ✅ Passa no parser `pynescript` (só sintaxe, não verifica tipos) |
| Testes da lógica | ✅ 16 testes em Python (`bot/test_smc_rules.py`) sobre FVG, entrada na zona, discount, pip, quantidade, nota A+/A/B/C e disparo do POI |
| Compilação no TradingView | v4, v5 e v6.1: ✅ compilaram e correram (prints do Nuno; v6.1 com o painel visível no EURUSD M15). **v7: ❌ ainda não carregada.** Primeiro passo obrigatório |
| Backtest com números | ❌ Não há resultados validados de nenhuma versão |
| Bot (fase 2) | Contrato pronto (alertas JSON, esquema, espaço de parâmetros) e réplica Python das regras-chave. Não há recetor nem execução |

### Tabela que só aparecia no ouro/prata: resolvido na v6.1
**Causa:** o painel e a coluna P/D só eram desenhados com `barstate.islast`. Com o mercado aberto, a estratégia (`calc_on_every_tick = false`) não calcula a vela em formação até ela fechar. A última vela calculada era a última fechada, onde `islast` é falso, e nada era desenhado. O ouro/prata foram vistos em **replay** (sem vela em formação), daí parecer depender do ativo.
**Correção:** desenhar também com `barstate.islastconfirmedhistory` (`drawNow`). A mudança de posição da v6 não tinha relação com o problema.

### Pedido do Nuno que deu origem à v7
"O painel deve indicar que pontos de interesse estão ativos e monitorizar os valores; quando detetar convergência forte num POI, assinalar de forma visível e colocar uma entrada com os parâmetros definidos."

| Pedido | Implementado | Por validar |
|---|---|---|
| POI ativos no painel, monitorizados | Secção "PONTOS DE INTERESSE": os 4 POI mais próximos, com setup/direção, faixa, distância em pips, estado ("a X pips" / "no POI" / "A TESTAR") e a nota que teriam se o preço lá chegasse agora (destacados a amarelo se cumprem o mínimo) | Se a informação é clara |
| Entrada quando há convergência forte no POI | **Modo POI** (por defeito): avalia a confluência no toque da entrada; entra a mercado com nota ≥ mínimo (A ou melhor) e vela de reação, durante até 3 velas | Qualidade das entradas e R/trade face ao modo limite |
| Sinal visível | ★ ENTRADA A+/A com setup e pontos + fundo amarelo; rótulo cinzento "bloqueado: motivo" quando um filtro impede | Visual |

---|---|---|
| Tabela compacta, sem resultados, só confluências | Painel de 2 colunas com 12 pontos; resultados por setup retirados | Se é legível e útil |
| Indicadores para validar a entrada e assinalar entradas A+ | Nota A+/A/B/C para compra e venda; ★ A+ no gráfico; nota no rótulo da ordem e no alerta; filtro de qualidade mínima | Se as A+ têm melhor R/trade |
| Tabela a funcionar fora de XAU/XAG | Posição configurável (ver problema em aberto) | No EURUSD |

---

## REGRA DO PROJETO: sem regressões

Não se remove, desliga ou altera nada que o Nuno não tenha pedido: valores por defeito, setups, filtros, regras de entrada, invalidação e validade das zonas. Cada versão só acrescenta ou corrige o que foi pedido. Antes de entregar, comparar com a versão anterior e listar todas as diferenças.
(Na conversa, "reversão" = regressão no código, não reversão de mercado. A v8 rejeitada desligou setups por causa desse equívoco.)

## v9: o que mudou face à v8

| Pedido | Implementação |
|---|---|
| Gráfico mais limpo: "as mais importantes e as mais recentes, nem oito nem oitenta" | Máximo de POI por lado (`maxPoiIn`, 3). Prioridade: OB e sweep+FVG (2) > FVG / reteste de um BOS (1) > restantes FVG (0); em empate, o mais recente. As zonas que saem são apagadas e não dão entrada; um POI "A TESTAR" nunca é apagado pelo limite. Liquidity sweeps: só os 2 mais recentes |
| Sessões como no print | Painel no formato de 4 colunas: sessões no topo (Sydney, Tóquio, Londres, Nova Iorque, com a hora local de cada praça; a aberta fica a verde), nota de compra/venda, contexto em pares (HTF/estrutura, D1/EMA, RSI/P-D, liquidez/zona, sessão/notícias, ATR/liquidez ▲▼), POI mais próximo de cada lado, ordem e rodapé |

## v8: o que mudou face à v7

| Pedido | Implementação |
|---|---|
| Todas as zonas de interesse SMC, e todas dão entrada quando confirmadas | Todas as OB válidas (também as de continuação, sem sweep) e todos os FVG são POI, com as mesmas regras dos restantes: entrada borda/50%/auto, stop, discount do impulso, nota mínima e vela de reação. Exceção, por ser uma opção já existente: com "OB: exigir sweep" ligado, as OB sem sweep ficam marcadas mas não entram |
| (bug encontrado na verificação) | Um POI confirmado mas bloqueado por um filtro (ex.: posição aberta) era dado como gasto e perdia-se. Agora só fica gasto quando entra, ou quando a janela de confirmação expira. O rótulo "bloqueado" aparece uma vez por zona. Um POI bloqueado não impede outro POI válido de entrar na mesma vela |
| (bug encontrado na verificação) | A mesma zona podia ser criada duas vezes (por exemplo, o FVG de um BOS repetido) e dar duas entradas. Agora não se duplica: a versão do BOS atualiza os dados de entrada da zona existente |
| Liquidity sweeps | Pavio além do último swing e fecho de volta: linha pontilhada + "SSL sweep" / "BSL sweep"; desaparecem ao fim da mesma validade das zonas |
| Painel compacto + sessões | Relógio de sessões (Sydney, Tóquio, Londres, NY; hora de NY a partir das 18h, horário de verão automático) e a mesma informação da v7 agrupada por linhas |

Não alterado: valores por defeito existentes, setups, filtros, risco/TP, invalidação e validade das zonas.

## 2. Histórico de versões

| Versão | Commit | Resumo |
|---|---|---|
| v1 | `717b762` | Original do Nuno: 8 setups, painel por setup, alerta de texto |
| v2 | `55896d7` | Viés HTF, score, proteções, parcial/BE/trailing, alertas JSON, features |
| v3 | `8d9b07a` | Remove OCO e TRIANGULO e o score. Filtros cancelam a ordem pendente. Só desenha o que deu ordem |
| v4 | `95a88f3` | RETESTE no toque, zonas com validade, até 4 TP, bolinhas TP/SL |
| v5 | `0eec682` | Multi-ativo (corrige a comissão do ouro que dava −223 545 no EURUSD), FVG com deslocamento, entrada adaptativa, discount do impulso, coluna P/D |
| v6 / v6.1 | `1282fbb` / `e2b2b5b` | Painel compacto de confluências com nota A+/A/B/C, ★ A+, filtro de qualidade, BOS vs CHoCH, RSI e OTE. v6.1: painel desenhado também na última vela fechada (aparecia só em replay) |
| v7 | `0d901a1` | Pontos de interesse monitorizados no painel; modo POI com entrada no toque quando a confluência é forte; sinal ★ ENTRADA e fundo destacado |

**Lições das iterações com o Nuno:**
- Quer **fiabilidade visual**: cada desenho tem de corresponder exatamente à lógica.
- **Menos complexidade.** Não acrescentar nada sem pedido.
- O painel serve para **validar entradas** (confluências), não para mostrar estatísticas.
- Postura pedida: focada, persistente e orientada a soluções.

---

## 3. Estrutura do script

| Linhas | Secção | O que faz |
|---|---|---|
| 62–162 | DEFINIÇÕES | Inputs em 7 grupos; em ② o modo de entrada (POI / limite), a nota mínima do POI, a vela de reação e a janela de confirmação |
| 164–260 | BASE | ATR, EMA 50/200, RSI, pivots, `pipSz`/`qStep`, `poiMode`/`poiRank`, modos de entrada, dados diários, estrutura HTF, horários de NY e filtros |
| 262–334 | ZONAS / POI | Tipo `Zones`: caixa (opcional), topo/base, entrada, stop, setup, sweep, deslocamento, discount, `arm`, `used`. `f_addZone` guarda sempre; `f_zDel` remove |
| 336–414 | ESTADO DE CADA LADO | Tipo `Side`, `f_fvg`, `f_zEntry`, `f_disc` |
| 416–604 | LÓGICA DE UM LADO | `f_side`: setups sobre **preços espelhados**; cria os POI com entrada e stop |
| 606–660 | OS DOIS LADOS | Candidato, BOS/CHoCH, dealing range |
| 662–695 | RANGE ASIÁTICO | Setup ASIA |
| 697–729 | ZONAS: PROJEÇÃO E LIMPEZA | Projeção, mitigação, expiração/invalidação, preço numa zona |
| 731–754 | CONTEXTO + CONFLUÊNCIAS | P/D do sinal, `f_grade` (12 pontos), `f_gradeRank` |
| 756–821 | PONTOS DE INTERESSE | No modo POI: descarta as limites das zonas, monitoriza cada POI (arm → confirmação em N velas → nota ≥ mínimo + reação), substitui o candidato por uma entrada a mercado; nota final `sgN`/`sgG` |
| 837–971 | ESTADO DA CONTA E DA ORDEM | Execuções, TP, bolinhas, R, limites diários |
| 973–1004 | ORDEM PENDENTE | Cancelamentos (só no modo limite) |
| 1006–1038 | POSIÇÃO ABERTA | HORA/TEMPO/SEXTA, BE, trailing |
| 1040–1103 | FILTROS | `ok` + `blk` |
| 1105–1189 | ORDENS | Entrada, TP, caixas, rótulo com nota, JSON |
| 1191–1202 | SINAL DO POI | ★ ENTRADA + `bgcolor`, ou rótulo "bloqueado: motivo" (`f_blkTxt`) |
| 1204–1230 | ALERTAS / VISUAL | Mensagem por vela; stop ativo; features `f_*` |
| 1232–fim | PAINEL | `drawNow` (última vela ou última fechada), coluna P/D, painel com nota, POI e contexto |

---|---|---|
| 49–145 | DEFINIÇÕES | Inputs em 7 grupos (① setups · ② zonas · ③ filtros · ④ proteções · ⑤ risco/saídas · ⑥ bot · ⑦ visual) |
| 147–241 | BASE | ATR, EMA 50/200, RSI, pivots, `pipSz`/`qStep` automáticos, modos de entrada, dados diários (D1, ADR, PDH/PDL), estrutura HTF (`f_htfBias`), horários de NY e filtros como funções |
| 243–270 | ZONAS NO GRÁFICO | Tipo `Zones` e `f_addZone` |
| 272–350 | ESTADO DE CADA LADO | Tipo `Side`, `f_fvg` (com deslocamento), `f_zEntry` (borda/50%/auto), `f_disc` (discount do impulso) |
| 352–540 | LÓGICA DE UM LADO | `f_side`: setups sobre **preços espelhados** (a venda é a compra com −preço) |
| 542–596 | OS DOIS LADOS | Escolha do candidato (desempate pelo HTF), BOS/CHoCH, **dealing range** (`drHi`/`drLo`/`drEq`) |
| 598–631 | RANGE ASIÁTICO | Setup ASIA (lógica da v1) |
| 633–667 | ZONAS: PROJEÇÃO E LIMPEZA | Projeção à frente, mitigação (esbatida), expiração e invalidação; diz se o preço está numa zona |
| 669–698 | CONTEXTO + CONFLUÊNCIAS | Premium/discount do sinal, `f_grade` (12 pontos → A+/A/B/C), nota do sinal `sgN`/`sgG` |
| 714–848 | ESTADO DA CONTA E DA ORDEM | Execuções, TP atingidos, bolinhas amarelas, R de cada trade, limites diários |
| 850–881 | ORDEM PENDENTE | Cancelamentos (validade, invalidação, janela, dia, sexta, notícias, horário, tendência) |
| 883–915 | POSIÇÃO ABERTA | HORA/TEMPO/SEXTA, BE, trailing |
| 917–980 | FILTROS | `ok` + `blk` (motivo; 16 = qualidade abaixo do mínimo) |
| 982–1066 | ORDENS | Entrada, TP1..TP4, caixas risco/alvo, rótulo com a nota, ★ A+, evento JSON `entry` |
| 1068–1071 | ALERTAS | Uma mensagem por fecho de vela |
| 1073–1094 | VISUAL / FEATURES | Stop ativo; 18 `plot` `f_*` na Janela de Dados |
| 1096–fim | PAINEL | Coluna Premium/Discount à frente do preço + painel de confluências |

---

## 4. Regras dos setups (definição das zonas / POI)

Os preços estão do lado da compra; a venda é o espelho.

| Setup | Disparo | Entrada | Stop | Cancela a limite se |
|---|---|---|---|---|
| **OB** | BOS do swing (`swingIn` = 5). OB = última vela de baixa na origem do impulso. Exige FVG e sweep (configurável) e entrada em discount do impulso | Limite. Auto: 50% (mean threshold) se a OB ≥ 1 ATR, senão a borda | Abaixo do mín(OB, mínimo da perna) − margem | Fecho abaixo da base da OB |
| **FVG** | Mesmo BOS. 1.º FVG ≥ 0.2 ATR com a vela do meio no sentido do movimento, em discount do impulso | Limite. Auto: 50% (CE) se o FVG ≥ 1 ATR, senão a borda | Abaixo do mínimo das 2 primeiras velas − margem | Fecho abaixo da base do FVG |
| **RETESTE** | Mesmo BOS; na vela da quebra ou nas 3 seguintes | Limite no nível quebrado (+ `retOffIn` ATR) | Nível − 1 ATR | Fecho abaixo de nível − 0.5 ATR |
| **SWEEP** | Varrimento de um swing baixo → CHoCH interno → FVG em discount do movimento | Limite, como o FVG | Abaixo do mínimo do sweep − margem | Fecho abaixo do mínimo do sweep |
| **DUPLO** | Fundos iguais (± 0.25 ATR, ≥ 8 velas) e fecho acima do pescoço | Mercado | Abaixo do fundo − margem | — |
| **ASIA** | Quebra do range asiático em Londres a favor do D1 e sem exaustão | Mercado | Outro lado do range | — (sem TP; fecha por hora) |

**Como se entra (v7):**
- **Modo POI (por defeito):** a coluna "Entrada" é a entrada do POI. Quando o preço lá chega, avalia a nota durante até 3 velas. Entra **a mercado no fecho** se a nota for ≥ mínimo, a entrada estiver em discount/premium do impulso e houver vela de reação. Usa o stop do POI. DUPLO e ASIA continuam a entrar a mercado no sinal.
- **Modo limite:** as zonas colocam uma ordem limite quando nascem (comportamento até à v6).

**Regras gerais:**
- **Prioridade na mesma vela (modo limite):** OB > SWEEP > FVG > RETESTE > DUPLO. No modo POI, um POI que dispara tem prioridade sobre DUPLO/ASIA.
- **Uma ordem de cada vez.** Um sinal no mesmo sentido não substitui a ordem pendente; um sinal contrário substitui-a.
- **Zonas no gráfico:** todas as zonas válidas, independentemente dos filtros. Ficam projetadas 3 h à frente, esbatidas quando são tocadas, e apagadas ao fim de 48 velas ou quando são invalidadas.

---

## 5. Painel de confluências e nota

**Pontos (1 cada, para compra e para venda):**
- HTF (4H);
- estrutura do gráfico (BOS/CHoCH);
- D1 (EMA 10);
- EMA 50/200 alinhadas;
- RSI 14 de um lado ou do outro dos 50;
- premium/discount no dealing range;
- OTE (62–79%);
- liquidez varrida nas últimas N velas;
- zona OB/FVG;
- killzone;
- fora das janelas de notícias;
- volatilidade normal.

| Nota | Regra |
|---|---|
| **A+** | ≥ 10 pontos **com HTF e P/D a favor** |
| **A** | ≥ 8 pontos com HTF ou D1 a favor |
| **B** | ≥ 6 pontos |
| **C** | Restantes |

**Onde é usada:**
- No painel, ao vivo, para os dois lados.
- No momento do sinal, para a direção do sinal; nas entradas em zona, o ponto "zona" conta.
- **No modo POI, no toque**: com o P/D medido na entrada do POI. É esta nota que decide a entrada.
- No rótulo da ordem, na ★ A+ do gráfico, no campo `grade` do JSON e no filtro *③ Qualidade mínima*.

**Painel (de cima para baixo):** nota de compra/venda ao vivo · **PONTOS DE INTERESSE** (4 mais próximos, com a nota que teriam no toque) · HTF, estrutura, D1, EMA, RSI, P/D, liquidez varrida · sessão/notícias, volatilidade, liquidez ▲/▼ · ordem · modo.

A regra da nota é fixa e **ainda não foi validada com backtest**.

---

## 6. Gestão do trade

```
sinal ─► filtros (ok/blk) ─► ORDEM
  limite: PENDENTE ──(enche)──► ABERTA ──► TP1..TP4 / SL / BE / TRAIL / HORA / TEMPO / SEXTA ──► FECHADA ±R
             └──(validade, invalidação, janela, dia, sexta, notícias, horário, tendência, sinal contrário)──► CANCELADA
  mercado: ABERTA no fecho da vela
```

- **Risco:** `riskIn`% do capital ÷ (stop × pointvalue), arredondado ao passo (auto: cripto 0.0001, resto 1). Abaixo de 1 passo, o trade é recusado.
- **Custos:** o script vem com **comissão 0**. É obrigatório defini-los nas Propriedades em cada ativo.
- **TP:** 1 a 4. Cada TPk fecha a sua % da posição inicial e o último fecha o resto. BE depois do TP1 (com 2+ TP), BE em X R e trailing ATR ou estrutura.
- **Bolinha amarela** em cada saída, com o tipo, os pips (`pipSz` automático) e o valor.

---

## 7. Contrato com o bot

Detalhe em `docs/BOT_INTEGRACAO.md` e `bot/alert_schema.json`.

- O formato é a **versão 4** (o JSON envia `"v":4`). A v6 só **acrescenta** campos: `grade`, `f.rsi` e `f.conf`.
- Eventos: `entry`, `cancel`, `move_sl`, `tp`, `close`, `closed`.
- `bot/param_space.json`: 79 inputs (57 otimizáveis), gerado por `bot/gen_param_space.py`. **Volta a gerá-lo sempre que um input mudar.**

---

## 8. Riscos conhecidos e pontos a verificar

**Compilação: o que me deixa menos seguro**
1. `strategy.exit` dentro de um `for` numa função (`f_exits`).
2. `strategy.closedtrades.exit_comment()` / `exit_bar_index()`.
3. Desestruturação de tuplos (`[nB, gB] = f_grade(...)`) dentro de um `if`.
4. `table.new` com uma posição vinda de um input.

**Comportamento**
1. **Modo POI muda o backtest:** as zonas deixam de entrar por limite e passam a entrar a mercado no fecho da vela de reação, com um stop mais largo em R. Comparar os dois modos.
2. Com a nota mínima "A", pode haver poucos trades. Ver o número de trades antes de concluir.
3. Saídas parciais: confirmar as quantidades na Lista de Trades.
4. No modo limite, com todos os setups ligados, o RETESTE quase não dispara. Avalia-se sozinho.
5. O filtro "discount do impulso" (ligado) também se aplica aos POI. Comparar ligado e desligado.
6. Notícias: janelas fixas diárias, não é um calendário real.
7. Limite de 500 desenhos: em históricos longos desaparecem os mais antigos. Os POI não dependem dos desenhos (são guardados em arrays).

---

## 9. Próximos passos

1. **Carregar a v7 no TradingView** (XAUUSD e EURUSD) e confirmar a secção POI do painel, o ★ ENTRADA e os rótulos de bloqueio.
2. **Backtest por setup**, com custos reais, M15 e M5, ≥ 2 anos. Descartar setups com menos de 30 trades.
3. **Validar o modo POI e a nota:** POI vs limite; POI com "A ou melhor" vs "Só A+" vs "B ou melhor"; vela de reação ligada vs desligada.
4. Testar os filtros um a um e as saídas (1 TP 2R vs 2 TP + BE vs trailing).
5. **Walk-forward:** otimizar em 2022–2024 e validar em 2025–2026.
6. **Fase 2:** completar a réplica Python (`bot/smc_rules.py`) para otimizar depressa, montar o recetor de webhook JSON v4 com execução em demo, e fazer forward test de 4–8 semanas.

---

## 10. Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `tradingview/NunoForex_SMC_Lab_v9.pine` | Estratégia atual |
| `tradingview/NunoForex_SMC_Lab_v1.pine` | Original (referência) |
| `docs/HANDOVER_v9.md` | Este documento |
| `docs/ANALISE_E_MELHORIAS.md` | Respostas SMC (FVG, OB), correções, guia do painel e da nota, método de teste |
| `docs/BOT_INTEGRACAO.md` | Alertas, features para treino, arquitetura do bot |
| `bot/smc_rules.py`, `bot/test_smc_rules.py` | Réplica Python das regras-chave (incl. `poi_step`) e os 16 testes (`python3 bot/test_smc_rules.py`) |
| `bot/alert_schema.json` | JSON Schema dos alertas |
| `bot/param_space.json`, `bot/gen_param_space.py` | Espaço de parâmetros e o seu gerador |

**Validar a sintaxe localmente:** instala `pynescript` com `pip install pynescript` e corre `python3 -c "from pynescript.ast import parse; parse(open('tradingview/NunoForex_SMC_Lab_v9.pine').read())"`. Demora alguns minutos.
