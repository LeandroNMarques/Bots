# Integração com o bot de IA (fase 2)

A v7 da estratégia foi preparada para três usos do bot:

1. **Executar:** receber os sinais por webhook e espelhar a estratégia num broker (demo primeiro).
2. **Aprender:** usar as features exportadas e a lista de trades para treinar um classificador ou filtro de sinais.
3. **Otimizar:** mudar inputs, correr o Testador de Estratégias e ler os resultados, com validação walk-forward.

---

## 1. Alertas (webhook)

**Como criar no TradingView:** Alerta → Condição: `NF SMC Lab v7` → **"alert() function calls only"** → Webhook URL do bot. Põe uma chave em *⑥ Bot e alertas → Chave do bot*.

Em cada fecho de vela com eventos é enviada **uma mensagem**:

```json
{
  "v": 4,
  "key": "SEGREDO",
  "source": "NunoForex SMC Lab",
  "symbol": "XAUUSD",
  "tickerid": "OANDA:XAUUSD",
  "tf": "15",
  "time": 1791654300000,
  "price": 2654.31,
  "events": [
    {"event": "cancel", "id": "FVG C #41", "reason": "substituído"},
    {"event": "entry", "id": "OB C #42", "setup": "OB", "grade": "A+", "side": "buy", "order": "limit",
     "entry": 2651.20, "sl": 2647.85, "tps": [2654.55, 2657.90], "tps_qty": [14, null],
     "qty": 29, "risk_pct": 1, "risk_px": 3.35, "expire_bars": 30, "invalid": 2648.52,
     "time_exit": false,
     "f": {"atr": 2.41, "atr_pct": 63.2, "htf": 1, "d1": 1, "sess": 2,
           "pd": 0.31, "ema_dist": 1.85, "risk_atr": 1.39, "sweep": true, "disp_x": 1.6, "bos": 1, "rsi": 58.2, "conf": 10}}
  ]
}
```

### Eventos e o que o bot deve fazer

| `event` | Quando | Ação do bot |
|---|---|---|
| `entry` | Um setup passou todos os filtros (no modo POI da v7, as zonas entram sempre a `market` no toque com confluência forte) | `market`: entra já. `limit`: coloca a limite em `entry`. Envia o SL e os TP ao broker: cada `tps[i]` fecha `tps_qty[i]`, e o último (`null`) fecha o resto. No ASIA `tps` vem vazio (fecha por hora). Recalcula a quantidade com o saldo real a partir de `risk_pct` e `risk_px`; `qty` é só a referência do backtest. |
| `cancel` | A limite expirou, foi invalidada ou substituída, ou um filtro deixou de se cumprir antes de encher (horário, notícias, tendência, sexta, limite diário, janela) | Cancela a ordem pendente com esse `id` |
| `move_sl` | BE, trailing ou BE depois do TP1 | Move o stop da posição `id` para `sl` |
| `tp` | O TP número `n` encheu na estratégia | Confirmação (o broker já deve ter executado esse TP) |
| `close` | Fecho por hora (ASIA), por tempo ou por sexta | Fecha a posição `id` a mercado |
| `closed` | O trade terminou na estratégia | Reconciliação: compara com o resultado real (`pnl`, `r`) |

**Regras para o bot:**
- Processa os eventos **pela ordem do array** (um `cancel` vem sempre antes do `entry` que o substitui).
- Usa o `id` como chave única (por exemplo no `clientOrderId` do broker).
- Rejeita mensagens com `key` errada ou `v` diferente de 4.
- O pine só sabe de janelas fixas. O bot deve consultar um **calendário económico real** e pode recusar entradas perto de eventos de impacto alto.
- O bot é a última linha de risco. Aplica sempre os seus próprios limites (exposição máxima, perda diária, spread máximo no momento da entrada).

O esquema formal está em [`bot/alert_schema.json`](../bot/alert_schema.json).

---

## 2. Dados para treino

### Features por vela (Janela de Dados → *Exportar dados do gráfico*)

| Coluna | Significado |
|---|---|
| `f_cand_dir` | 1/−1 se houve candidato (antes dos filtros), 0 se não houve |
| `f_setup` | 1 OB · 2 FVG · 3 RETESTE · 4 SWEEP · 5 DUPLO · 6 ASIA |
| `f_taken` | 1 se a ordem foi enviada |
| `f_block` | Motivo da recusa: 0 aceite · 1 direção · 2 tendência · 3 horário · 4 PD · 5 risco · 6 preço já passou · 8 volatilidade · 9 janela · 10 notícias · 11 sexta · 12 limites diários · 13 já em posição · 14 sem deslocamento · 99 aquecimento |
| `f_entry`, `f_sl`, `f_tp` | Níveis do candidato (`f_tp` só existe se foi aceite) |
| `f_risk_atr` | Distância do stop em ATR |
| `f_sweep` | Houve sweep de liquidez antes |
| `f_disp_x` | Maior corpo do impulso (ou da vela de entrada) em ATR |
| `f_bos` | Direção do último BOS no timeframe do gráfico |
| `f_pd` | Posição da entrada no último swing (0 = fundo, 1 = topo) |
| `f_atr`, `f_atr_pct` | ATR(14) e o seu percentil nas últimas 250 velas |
| `f_ema_dist` | (fecho − EMA200) / ATR |
| `f_htf`, `f_d1` | Viés de estrutura HTF e tendência pela EMA 10 diária |
| `f_sess` | 0 fora · 1 Ásia · 2 killzone de Londres · 3 killzone de NY · 4 resto de Londres/NY |
| `f_day_pnl` | PnL do dia em % |

**Rotular os candidatos (incluindo os recusados):** com o OHLC exportado, simula cada candidato (entrada, SL e TP em R fixo) e guarda o resultado em R. Assim o modelo aprende também com os sinais que os filtros cortaram, e a amostra cresce bastante.

### Lista de trades (Testador → *Exportar*)
A coluna de sinal traz o nome do setup. O ID `SETUP C|V #n` liga cada trade ao evento `entry` do alerta.

---

## 3. Otimização dirigida pela IA

[`bot/param_space.json`](../bot/param_space.json) lista os inputs com o **título exato** que aparece nas definições, o tipo, o valor por omissão e o intervalo sugerido para otimizar.

**Arquitetura recomendada**

```
                 ┌────────────────────────────────────────────┐
                 │  Orquestrador de IA (Python)               │
                 │  • escolhe parâmetros (Optuna/bayesiano)   │
                 │  • walk-forward: treino 2022-24, teste 25-26│
                 │  • guarda tudo (SQLite/Parquet)            │
                 └───────┬──────────────────────┬─────────────┘
                         │                      │
        (A) réplica Python da lógica      (B) TradingView (validação)
        rápida: milhares de testes        Playwright muda os inputs,
        sobre OHLC exportado              lê o Resumo de Performance
                         │                e exporta a Lista de Trades
                         └──────────┬───────────┘
                                    ▼
                   Só passam os conjuntos que batem nos dois
                   e que são estáveis fora da amostra
                                    ▼
                    Forward test: webhook JSON → bot → conta demo
```

- **(A) Réplica Python.** A lógica da v1 nasceu em Python, por isso a réplica é o caminho natural para buscas grandes. O TradingView é lento e limitado para milhares de corridas.
- **(B) TradingView** fica como a "verdade" final de cada candidato (poucos testes, a confirmar a réplica). A automação do browser deve ser leve e respeitar os termos de utilização do TradingView. Usa as exportações oficiais em vez de *scraping* agressivo.
- **Métrica-alvo:** não otimizes o lucro líquido. Usa, por exemplo, expectativa em R × √trades, com penalização por DD e um mínimo de 30 trades por setup.
- **Anti-overfitting:** poucos parâmetros de cada vez, intervalos com significado de mercado, out-of-sample intocado, Monte Carlo à ordem dos trades e, no fim, forward test em demo.
