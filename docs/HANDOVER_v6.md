# Handover: NunoForex SMC Lab v6

**Data:** 14/10/2026 (v6) · **Branch:** `claude/smc-gold-trading-indicator-24szce` · **PR:** [LeandroNMarques/Bots#1](https://github.com/LeandroNMarques/Bots/pull/1)
**Ficheiro principal:** `tradingview/NunoForex_SMC_Lab_v6.pine` (Pine Script v6, `strategy()`, multi-ativo)

---

## 1. Estado atual: ler primeiro

| Item | Estado |
|---|---|
| Sintaxe Pine | ✅ Passa no parser `pynescript` (só sintaxe, não verifica tipos) |
| Compilação no TradingView | v4: ✅ compilou. v6: ❌ **ainda não**. Primeiro passo obrigatório |
| Teste no TradingView | A v4 compilou e correu (print do Nuno em EURUSD M5). A v5 compilou (o Nuno usou-a em XAU/XAG/EURUSD); a tabela não aparecia no EURUSD, causa não confirmada (ver risco 9). A v6 ainda não foi carregada |
| Backtest com números | ❌ Não há resultados validados de nenhuma versão |
| Bot (fase 2) | Só o contrato: alertas JSON, esquema e espaço de parâmetros. Não há código do bot |

### Pedidos do Nuno no teste da v4 (EURUSD M5) e onde ficaram na v5
| # | Pedido / problema | Implementado em | Por validar no TradingView |
|---|---|---|---|
| 1 | −223 545 (−2235 R) num trade | Comissão fixa do ouro (0.175/contrato) aplicada a 333 mil unidades. `strategy()` com comissão 0; custos por ativo nas Propriedades | Resultados realistas noutros ativos |
| 2 | FVG: velas da mesma cor? | `f_fvg`: vela do meio no sentido do movimento (`fvgDirIn`) | Menos FVG, mais limpos |
| 3 | OB largas: entrada a meio | `f_zEntry`: Auto 50% se a zona ≥ `obWideIn` ATR (também no FVG) | Entradas nas OB largas |
| 4 | Entradas fora dos sítios | `f_disc`: zona só é negociada em discount/premium do impulso; P/D no dealing range; zonas mitigadas esbatidas | Se as entradas ficam nas zonas certas |
| 5 | Tabela de convergência | Painel "Confluências" com 10 pontos + leitura (sempre visível); resultados noutra tabela | Se aparece e se ajuda |
| 6 | Coluna premium/discount à frente do preço | Secção PAINEL: `pdBoxP`/`pdBoxD`/`pdEqLn` no dealing range | Visual |
| 7 | Mais ativos além do ouro | `pipSz` e `qStep` automáticos, comissão 0 | Forex, índices, cripto |

---|---|---|---|
| 1 | RETESTE deve entrar no **toque** da zona, não no fecho | `f_side`, bloco "reteste": ordem limite no nível quebrado | Se enche no toque e se o stop (1 ATR) é adequado |
| 2 | Aparecem só 2–3 OB num período longo | Todas as OB válidas desenhadas (`f_addZone`) + a pendente já não é substituída por qualquer sinal (`pendModeIn`, blk 15) | Se o número de OB marcadas e de trades OB é razoável |
| 3 | OB/FVG devem desaparecer ao fim de X velas e ficar ~3 h à frente do preço | Secção "ZONAS: PROJEÇÃO E LIMPEZA" (`zoneLifeIn` = 48, `aheadHIn` = 3) | Visual |
| 4 | Bolinha amarela no TP/SL com pips/valor; até 4 TP (1 por defeito) | Loop de `strategy.closedtrades` (labels) + `f_exits` com TP1..TP4 | Se as parciais fecham as quantidades certas |
| 5 | Tabela de confluências não aparecia | Painel "Confluências (agora)" reescrito sem `merge`/`clear` | Se aparece. **A causa na v3 nunca foi confirmada** |

Os "+16 / −16" no gráfico são marcadores nativos do TradingView, não do script. Desligam-se em *Estilo → Negociações no gráfico*.

---

## 2. Histórico de versões

| Versão | Commit | Resumo |
|---|---|---|
| v1 | `717b762` | Original do Nuno: 8 setups, painel por setup, alerta de texto |
| v2 | `55896d7` | Viés HTF, score, proteções, parcial/BE/trailing, alertas JSON, features. Deixou de existir |
| v3 | `8d9b07a` | Remove OCO e TRIANGULO (a pedido) e o score. Filtros passam a cancelar a ordem pendente. Só desenha a ordem aceite. Checklist |
| v4 | `95a88f3` | RETESTE no toque, zonas com validade, até 4 TP, bolinhas TP/SL, painel ao vivo |
| v5 | `0eec682` | Multi-ativo, FVG com deslocamento, entrada adaptativa, discount do impulso, coluna P/D |
| v6 | (este) | Painel compacto só de confluências (12 pontos) com nota A+/A/B/C, ★ A+ no gráfico, filtro de qualidade, BOS vs CHoCH, RSI e OTE |

Lição das iterações: o Nuno quer **menos complexidade e mais fiabilidade visual**. Cada desenho tem de corresponder exatamente à lógica. Não acrescentar funcionalidades sem pedido.

---

## 3. Estrutura do script (por secção)

| Linhas | Secção | O que faz |
|---|---|---|
| 43–137 | DEFINIÇÕES | Inputs em 7 grupos (① setups … ⑦ visual) |
| 139–232 | BASE (inclui `pipSz`, `qStep`, modos de entrada) | ATR, EMA200, pivots, pedido diário (tendência D1, ADR, PDH/PDL), viés HTF (`f_htfBias`), horários de NY, filtros como funções (`f_sessOk`, `f_trendOk`, `f_inNews`, `f_inKZ`) |
| 234–261 | ZONAS NO GRÁFICO | Tipo `Zones` e `f_addZone` (caixa OB/FVG ou linha de nível) |
| 263–341 | ESTADO DE CADA LADO (+ `f_zEntry`, `f_disc`) | Tipo `Side` (pivots, BOS, reteste, sweep, duplo), FVG e helpers |
| 343–531 | LÓGICA DE UM LADO | `f_side`: deteta os setups sobre **preços espelhados** (a venda é a compra com `-preço`) |
| 533–584 | OS DOIS LADOS (+ dealing range `drHi`/`drLo`) | Chama `f_side` para a compra e para a venda e escolhe o candidato (desempate pelo HTF) |
| 586–619 | RANGE ASIÁTICO | Setup ASIA (lógica da v1, intacta) |
| 621–655 | ZONAS: PROJEÇÃO, MITIGAÇÃO E LIMPEZA | Projeta as zonas à frente, apaga as que expiraram ou foram invalidadas, diz se o preço está numa zona |
| 677–811 | ESTADO DA CONTA E DA ORDEM | Variáveis `var`, deteção de execução, TP atingidos, bolinhas, trade fechado (R), limites diários |
| 813–844 | ORDEM PENDENTE | Cancela a limite por validade, invalidação, janela, limite diário, sexta, notícias, horário ou tendência |
| 846–878 | POSIÇÃO ABERTA | Fecho por HORA/TEMPO/SEXTA, BE, trailing; volta a emitir as saídas |
| 880–940 | FILTROS | `ok` + `blk` (código do motivo da recusa) |
| 942–1024 | ORDENS | Entrada, quantidades dos TP, saídas, caixas risco/alvo, evento `entry` |
| 1026–1029 | ALERTAS | Uma mensagem JSON (ou texto) por fecho de vela com todos os eventos |
| 1031–1052 | VISUAL / FEATURES | Linha do stop ativo; 18 `plot` na Janela de Dados (`f_*`) |
| 1054–fim | PAINEL | Coluna P/D, tabela de confluências (cima), resultados por setup (baixo) |

---

## 4. Regras dos setups (v5)

Todos os preços abaixo estão do lado da compra; a venda é o espelho.

| Setup | Disparo | Ordem | Stop | Invalidação (cancela a limite) |
|---|---|---|---|---|
| **OB** | BOS (fecho acima do último swing alto, `swingIn` = 5). OB = 1.ª vela de baixa a partir do mínimo da perna (até 5 velas antes). Exige FVG e sweep (configurável) e entrada em discount do impulso | Limite: Auto (50% se a OB ≥ 1 ATR, senão borda) | Abaixo do mín(OB, mínimo da perna) − margem | Fecho abaixo da base da OB |
| **FVG** | Mesmo BOS; 1.º FVG ≥ 0.2 ATR no impulso, vela do meio no sentido do movimento, entrada em discount do impulso | Limite: Auto (CE 50% se o FVG ≥ 1 ATR, senão borda) | Abaixo do mínimo das 2 primeiras velas do FVG − margem | Fecho abaixo da base do FVG |
| **RETESTE** | Mesmo BOS; sai na vela da quebra ou numa das 3 seguintes se a vela tiver OB/FVG | **Limite no nível quebrado** (+ `retOffIn` × ATR) | Nível − `retSlIn` × ATR (1.0) | Fecho abaixo de nível − 0.5 ATR |
| **SWEEP** | Mínimo varre um swing baixo → CHoCH interno (`intLenIn` = 3) → FVG (em discount do movimento desde o sweep) | Limite: Auto, como o FVG | Abaixo do mínimo do sweep − margem | Fecho abaixo do mínimo do sweep |
| **DUPLO** | 2 fundos iguais (± 0.25 ATR, ≥ 8 velas) e fecho acima do pescoço | Mercado | Abaixo do fundo − margem | — |
| **ASIA** | Quebra do range asiático em Londres, a favor do D1 e sem exaustão | Mercado | Outro lado do range | — (sem TP; fecha às 12h–18h NY ou na mudança de dia) |

- **Prioridade na mesma vela:** OB > SWEEP > FVG > RETESTE > DUPLO. Se a compra e a venda derem sinal na mesma vela, decide o viés HTF.
- **Uma ordem de cada vez.** Com uma limite pendente, os sinais **no mesmo sentido** são ignorados (blk 15) e um sinal **contrário** substitui-a. Pode mudar-se para "Substituir sempre".
- **Zonas desenhadas:** todas as OB, FVG, níveis e FVG de sweep que cumprem a definição e cujo setup está ligado, **independentemente dos filtros**. As caixas risco/alvo mostram só as ordens enviadas, a cinzento se foram canceladas.

---

## 5. Gestão da ordem e do trade

```
sinal ─► filtros (ok/blk) ─► ORDEM
  limite: PENDENTE ──(enche)──► ABERTA ──► TP1..TPn / SL / BE / TRAIL / HORA / TEMPO / SEXTA ──► FECHADA ±R
             └──(validade, invalidação, horário, notícias, tendência, sexta, limite diário, sinal contrário)──► CANCELADA
  mercado: ABERTA no fecho da vela
```

- **Risco:** `riskIn`% do capital ÷ (distância ao stop × pointvalue), arredondado para baixo ao `qtyStepIn`. Se ficar abaixo de 1 passo, o trade é recusado.
- **TP:** `nTpIn` (1–4). O TPk fecha `tpkPIn`% da quantidade **inicial**, em quantidade absoluta. O último TP fecha o resto. IDs das saídas: `T1 <id>` … `T4 <id>`. No ASIA, `X <id>` (só stop).
- **Stop dinâmico:** BE ao atingir X R, BE depois do TP1 (com 2+ TP), trailing ATR ou estrutura a partir de N R. A cada mudança volta a emitir todas as saídas por atingir (`f_exits`).
- **ID único de cada trade:** `SETUP C|V #n`. `riskCash[id]` guarda o risco em dinheiro, o que dá o R exato mesmo com parciais.

---

## 6. Contrato com o bot

Detalhe em `docs/BOT_INTEGRACAO.md` e `bot/alert_schema.json` (versão **4**; a v5 não mudou o formato dos alertas).

- Um alerta "alert() function calls only" envia uma mensagem por fecho de vela: `{"v":4,"key":…,"symbol":…,"events":[…]}`.
- Eventos: `entry` (com `tps` e `tps_qty`), `cancel` (com o motivo), `move_sl`, `tp` (n), `close` (HORA/TEMPO/SEXTA), `closed` (pnl, r).
- `bot/param_space.json`: 77 inputs com o título exato, marcados como otimizáveis com intervalo. É gerado por `bot/gen_param_space.py`. **Volta a gerá-lo sempre que um input mudar.**

---

## 7. Riscos conhecidos e pontos a verificar primeiro no TradingView

**Compilação: o que me deixa menos seguro**
1. `strategy.exit` dentro de um `for` dentro de uma função (`f_exits`).
2. `strategy.closedtrades.exit_comment()`, `exit_bar_index()` e `label.style_circle`.
3. `str.substring(s, 2)` e `int(str.tonumber(...))` para ler "TP2".
4. Métodos de box (`set_right`, `get_top`, `delete`) sobre caixas já apagadas automaticamente pelo limite de 500.

**Comportamento**
1. **Saídas parciais:** confirmar na Lista de Trades que TP1/TP2 fecham as quantidades pedidas e que o último fecha o resto.
2. **Com todos os setups ligados**, o RETESTE quase nunca dispara (prioridade + ordem pendente no mesmo sentido). Para o avaliar, liga só o RETESTE.
3. **Zonas e filtros:** as zonas aparecem mesmo quando os filtros recusam o trade. É intencional (mapa de estrutura), mas pode voltar a parecer "trade em falta". Confirmar com o Nuno.
4. **Stop do RETESTE** é por ATR, não por estrutura. Pode ser apertado em M5.
5. **Pip automático**: forex 10 ticks, ouro 0.1, prata 0.01, outros 1 tick. Pode ser definido à mão. **Custos**: o script vem com comissão 0; é obrigatório pô-los nas Propriedades em cada ativo.
6. **Notícias:** janelas fixas diárias (08:15–08:45 e 09:45–10:15 NY), não é um calendário.
7. **Limite de desenhos:** 500 caixas/linhas/labels. Em históricos longos, o TradingView apaga as mais antigas.
8. **Filtro de discount do impulso** (ligado por defeito) reduz o número de trades de FVG/SWEEP. Comparar ligado e desligado.
9. **Tabela invisível no EURUSD (v5):** o único código que muda por símbolo é o cálculo do pip, que não gera erro. Hipóteses: (a) outra tabela no mesmo canto (o Nuno tem o indicador Killzones) — a v6 tem posição configurável; (b) erro de execução — pedir o texto do "!" vermelho.
10. **Nota A+/A/B/C:** regra fixa (secção do painel em ANALISE_E_MELHORIAS.md). Validar com backtest se "A ou melhor" melhora o R/trade.
11. **Réplica Python:** a nota e as regras da v5 têm 11 testes em `bot/test_smc_rules.py`.

---

## 8. Próximos passos (por ordem)

1. **Compilar a v6 no TradingView** e corrigir eventuais erros de tipo.
2. **Replay** em XAUUSD M15 e EURUSD M5 nos períodos dos prints do Nuno, verificando os 7 pontos da secção 1, um a um.
3. **Backtest setup a setup** (um ligado de cada vez), M15 e M5, ≥ 2 anos. Anotar trades, % ganhas, PF, R/trade e DD no painel "Resultados por setup". Descartar setups com menos de 30 trades.
4. **Filtros um a um** sobre os setups que ficarem (killzone, HTF, P/D, volatilidade) e **saídas** (1 TP 2R vs 2 TP + BE vs trailing).
5. **Walk-forward** com a janela de datas: otimizar em 2022–2024 e validar em 2025–2026.
6. **Fase 2 (bot):** réplica em Python da lógica para otimizar depressa, recetor de webhook que valida o JSON v4 e executa em conta demo, e forward test de 4–8 semanas antes de dinheiro real.

---

## 9. Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `tradingview/NunoForex_SMC_Lab_v6.pine` | Estratégia atual |
| `tradingview/NunoForex_SMC_Lab_v1.pine` | Original (referência) |
| `docs/ANALISE_E_MELHORIAS.md` | Correções da v5/v6, guia do painel, método de teste |
| `docs/BOT_INTEGRACAO.md` | Alertas, features para treino, arquitetura do bot |
| `docs/HANDOVER_v6.md` | Este documento |
| `bot/smc_rules.py`, `bot/test_smc_rules.py` | Réplica Python das regras-chave e os seus testes (9 testes) |
| `bot/alert_schema.json` | JSON Schema do alerta v4 |
| `bot/param_space.json`, `bot/gen_param_space.py` | Espaço de parâmetros e o seu gerador |

**Validar a sintaxe localmente:** `pip install pynescript` e, num script Python, `from pynescript.ast import parse; parse(open(f).read())`. Demora alguns minutos num ficheiro deste tamanho.
