# Handover: NunoForex SMC Lab v6

**Data:** 14/10/2026 · **Branch:** `claude/smc-gold-trading-indicator-24szce` · **PR:** [LeandroNMarques/Bots#1](https://github.com/LeandroNMarques/Bots/pull/1) · **Commit da v6:** `1282fbb`
**Ficheiro principal:** `tradingview/NunoForex_SMC_Lab_v6.pine` (Pine Script v6, `strategy()`, 1189 linhas, multi-ativo; desenhado para XAUUSD M15/M5)

---

## 1. Estado atual: ler primeiro

| Item | Estado |
|---|---|
| Sintaxe Pine | ✅ Passa no parser `pynescript` (só sintaxe, não verifica tipos) |
| Testes da lógica | ✅ 11 testes em Python (`bot/test_smc_rules.py`) sobre FVG, entrada na zona, discount, pip, quantidade e nota A+/A/B/C |
| Compilação no TradingView | v4 e v5: ✅ compilaram e correram (prints do Nuno). **v6: ❌ ainda não carregada.** Primeiro passo obrigatório |
| Backtest com números | ❌ Não há resultados validados de nenhuma versão |
| Bot (fase 2) | Contrato pronto (alertas JSON, esquema, espaço de parâmetros) e réplica Python das regras-chave. Não há recetor nem execução |

### Tabela que só aparecia no ouro/prata: resolvido na v6.1
**Causa:** o painel e a coluna P/D só eram desenhados com `barstate.islast`. Com o mercado aberto, a estratégia (`calc_on_every_tick = false`) não calcula a vela em formação até ela fechar. A última vela calculada era a última fechada, onde `islast` é falso, e nada era desenhado. O ouro/prata foram vistos em **replay** (sem vela em formação), daí parecer depender do ativo.
**Correção:** desenhar também com `barstate.islastconfirmedhistory` (`drawNow`). A mudança de posição da v6 não tinha relação com o problema.

### Pedido do Nuno que deu origem à v6
| Pedido | Implementado | Por validar |
|---|---|---|
| Tabela compacta, sem resultados, só confluências | Painel de 2 colunas com 12 pontos; resultados por setup retirados | Se é legível e útil |
| Indicadores para validar a entrada e assinalar entradas A+ | Nota A+/A/B/C para compra e venda; ★ A+ no gráfico; nota no rótulo da ordem e no alerta; filtro de qualidade mínima | Se as A+ têm melhor R/trade |
| Tabela a funcionar fora de XAU/XAG | Posição configurável (ver problema em aberto) | No EURUSD |

---

## 2. Histórico de versões

| Versão | Commit | Resumo |
|---|---|---|
| v1 | `717b762` | Original do Nuno: 8 setups, painel por setup, alerta de texto |
| v2 | `55896d7` | Viés HTF, score, proteções, parcial/BE/trailing, alertas JSON, features |
| v3 | `8d9b07a` | Remove OCO e TRIANGULO e o score. Filtros cancelam a ordem pendente. Só desenha o que deu ordem |
| v4 | `95a88f3` | RETESTE no toque, zonas com validade, até 4 TP, bolinhas TP/SL |
| v5 | `0eec682` | Multi-ativo (corrige a comissão do ouro que dava −223 545 no EURUSD), FVG com deslocamento, entrada adaptativa, discount do impulso, coluna P/D |
| v6 / v6.1 | `1282fbb` + correção do painel | Painel compacto de confluências com nota A+/A/B/C, ★ A+, filtro de qualidade, BOS vs CHoCH, RSI e OTE |

**Lições das iterações com o Nuno:**
- Quer **fiabilidade visual**: cada desenho tem de corresponder exatamente à lógica.
- **Menos complexidade.** Não acrescentar nada sem pedido.
- O painel serve para **validar entradas** (confluências), não para mostrar estatísticas.
- Postura pedida: focada, persistente e orientada a soluções.

---

## 3. Estrutura do script

| Linhas | Secção | O que faz |
|---|---|---|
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

## 4. Regras dos setups

Os preços estão do lado da compra; a venda é o espelho.

| Setup | Disparo | Entrada | Stop | Cancela a limite se |
|---|---|---|---|---|
| **OB** | BOS do swing (`swingIn` = 5). OB = última vela de baixa na origem do impulso. Exige FVG e sweep (configurável) e entrada em discount do impulso | Limite. Auto: 50% (mean threshold) se a OB ≥ 1 ATR, senão a borda | Abaixo do mín(OB, mínimo da perna) − margem | Fecho abaixo da base da OB |
| **FVG** | Mesmo BOS. 1.º FVG ≥ 0.2 ATR com a vela do meio no sentido do movimento, em discount do impulso | Limite. Auto: 50% (CE) se o FVG ≥ 1 ATR, senão a borda | Abaixo do mínimo das 2 primeiras velas − margem | Fecho abaixo da base do FVG |
| **RETESTE** | Mesmo BOS; na vela da quebra ou nas 3 seguintes | Limite no nível quebrado (+ `retOffIn` ATR) | Nível − 1 ATR | Fecho abaixo de nível − 0.5 ATR |
| **SWEEP** | Varrimento de um swing baixo → CHoCH interno → FVG em discount do movimento | Limite, como o FVG | Abaixo do mínimo do sweep − margem | Fecho abaixo do mínimo do sweep |
| **DUPLO** | Fundos iguais (± 0.25 ATR, ≥ 8 velas) e fecho acima do pescoço | Mercado | Abaixo do fundo − margem | — |
| **ASIA** | Quebra do range asiático em Londres a favor do D1 e sem exaustão | Mercado | Outro lado do range | — (sem TP; fecha por hora) |

**Regras gerais:**
- **Prioridade na mesma vela:** OB > SWEEP > FVG > RETESTE > DUPLO.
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
- No rótulo da ordem, na ★ A+ do gráfico, no campo `grade` do JSON e no filtro *③ Qualidade mínima*.

**Em baixo no painel:** sessão, notícias, ATR em pips, distância à liquidez acima/abaixo e a ordem atual.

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
1. Painel em tempo real: confirmar no EURUSD com o mercado aberto que aparece logo ao carregar (correção v6.1).
2. Saídas parciais: confirmar as quantidades na Lista de Trades.
3. Com todos os setups ligados, o RETESTE quase não dispara (prioridade e ordem pendente). Avalia-se sozinho.
4. O filtro "discount do impulso" (ligado) reduz os trades de FVG/SWEEP. Comparar ligado e desligado.
5. Notícias: janelas fixas diárias, não é um calendário real.
6. Limite de 500 desenhos: em históricos longos desaparecem os mais antigos.

---

## 9. Próximos passos

1. **Carregar a v6.1 no TradingView** (XAUUSD e EURUSD, com o mercado aberto e em replay) e confirmar o painel e a coluna P/D.
2. **Backtest por setup**, com custos reais, M15 e M5, ≥ 2 anos. Descartar setups com menos de 30 trades.
3. **Validar a nota:** para cada setup, comparar o filtro de qualidade mínima em "Todas", "A ou melhor" e "Só A+". Se as A+ forem melhores, tornar "A ou melhor" o padrão.
4. Testar os filtros um a um e as saídas (1 TP 2R vs 2 TP + BE vs trailing).
5. **Walk-forward:** otimizar em 2022–2024 e validar em 2025–2026.
6. **Fase 2:** completar a réplica Python (`bot/smc_rules.py`) para otimizar depressa, montar o recetor de webhook JSON v4 com execução em demo, e fazer forward test de 4–8 semanas.

---

## 10. Ficheiros

| Ficheiro | Conteúdo |
|---|---|
| `tradingview/NunoForex_SMC_Lab_v6.pine` | Estratégia atual |
| `tradingview/NunoForex_SMC_Lab_v1.pine` | Original (referência) |
| `docs/HANDOVER_v6.md` | Este documento |
| `docs/ANALISE_E_MELHORIAS.md` | Respostas SMC (FVG, OB), correções, guia do painel e da nota, método de teste |
| `docs/BOT_INTEGRACAO.md` | Alertas, features para treino, arquitetura do bot |
| `bot/smc_rules.py`, `bot/test_smc_rules.py` | Réplica Python das regras-chave e os 11 testes (`python3 bot/test_smc_rules.py`) |
| `bot/alert_schema.json` | JSON Schema dos alertas |
| `bot/param_space.json`, `bot/gen_param_space.py` | Espaço de parâmetros e o seu gerador |

**Validar a sintaxe localmente:** instala `pynescript` com `pip install pynescript` e corre `python3 -c "from pynescript.ast import parse; parse(open('tradingview/NunoForex_SMC_Lab_v6.pine').read())"`. Demora alguns minutos.
