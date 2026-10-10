# NunoForex Bots: SMC no ouro (XAUUSD)

| Ficheiro | O que é |
|---|---|
| [`tradingview/NunoForex_SMC_Lab_v2.pine`](tradingview/NunoForex_SMC_Lab_v2.pine) | **Estratégia atual.** 8 setups SMC, score de confluência, proteções, gestão do trade, alertas JSON para o bot e features para a IA |
| [`tradingview/NunoForex_SMC_Lab_v1.pine`](tradingview/NunoForex_SMC_Lab_v1.pine) | Versão anterior (referência) |
| [`docs/ANALISE_v1_MELHORIAS_v2.md`](docs/ANALISE_v1_MELHORIAS_v2.md) | Diagnóstico da v1, o que muda na v2 e o método de teste |
| [`docs/BOT_INTEGRACAO.md`](docs/BOT_INTEGRACAO.md) | Contrato dos alertas, dados para treino e arquitetura do bot (fase 2) |
| [`bot/alert_schema.json`](bot/alert_schema.json) | JSON Schema das mensagens de webhook |
| [`bot/param_space.json`](bot/param_space.json) | Inputs da estratégia (títulos exatos) e intervalos para otimização |
| [`bot/gen_param_space.py`](bot/gen_param_space.py) | Regenera o `param_space.json` a partir do `.pine` |

## Começar
1. TradingView → Pine Editor → cola `NunoForex_SMC_Lab_v2.pine` → *Adicionar ao gráfico* (OANDA:XAUUSD, M15 ou M5).
2. Propriedades → define o *slippage* e ativa o *Bar Magnifier* se a tua conta o permitir.
3. Segue o método em `docs/ANALISE_v1_MELHORIAS_v2.md` §3.
4. Para o bot: um alerta com "alert() function calls only" e o webhook (ver `docs/BOT_INTEGRACAO.md`).

Sempre que mudares inputs no `.pine`, corre `python3 bot/gen_param_space.py tradingview/NunoForex_SMC_Lab_v2.pine bot/param_space.json`.
