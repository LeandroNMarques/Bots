# NunoForex Bots: SMC no ouro (XAUUSD)

| Ficheiro | O que é |
|---|---|
| [`tradingview/NunoForex_SMC_Lab_v4.pine`](tradingview/NunoForex_SMC_Lab_v4.pine) | **Estratégia atual.** 6 setups SMC, zonas OB/FVG com validade, até 4 TP, painel de confluências ao vivo, proteções, gestão do trade, alertas JSON para o bot e features para a IA |
| [`tradingview/NunoForex_SMC_Lab_v1.pine`](tradingview/NunoForex_SMC_Lab_v1.pine) | Versão anterior (referência) |
| [`docs/ANALISE_E_MELHORIAS.md`](docs/ANALISE_E_MELHORIAS.md) | Erros encontrados, o que muda na v4, como ler o painel e o método de teste |
| [`docs/HANDOVER_v4.md`](docs/HANDOVER_v4.md) | **Handover**: estado, estrutura do código, regras, riscos e próximos passos |
| [`docs/BOT_INTEGRACAO.md`](docs/BOT_INTEGRACAO.md) | Contrato dos alertas, dados para treino e arquitetura do bot (fase 2) |
| [`bot/alert_schema.json`](bot/alert_schema.json) | JSON Schema das mensagens de webhook |
| [`bot/param_space.json`](bot/param_space.json) | Inputs da estratégia (títulos exatos) e intervalos para otimização |
| [`bot/gen_param_space.py`](bot/gen_param_space.py) | Regenera o `param_space.json` a partir do `.pine` |

## Começar
1. TradingView → Pine Editor → cola `NunoForex_SMC_Lab_v4.pine` → *Adicionar ao gráfico* (OANDA:XAUUSD, M15 ou M5).
2. Propriedades → define o *slippage* e ativa o *Bar Magnifier* se a tua conta o permitir.
3. Segue o método em `docs/ANALISE_E_MELHORIAS.md`.
4. Para o bot: um alerta com "alert() function calls only" e o webhook (ver `docs/BOT_INTEGRACAO.md`).

Sempre que mudares inputs no `.pine`, corre `python3 bot/gen_param_space.py tradingview/NunoForex_SMC_Lab_v4.pine bot/param_space.json`.
