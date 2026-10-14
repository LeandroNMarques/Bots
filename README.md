# NunoForex Bots: SMC no ouro (XAUUSD)

| Ficheiro | O que é |
|---|---|
| [`tradingview/NunoForex_SMC_Lab_v9.pine`](tradingview/NunoForex_SMC_Lab_v9.pine) | **Estratégia atual (multi-ativo).** 6 setups SMC, zonas OB/FVG com validade e entrada adaptativa, coluna Premium/Discount, até 4 TP, pontos de interesse (POI) monitorizados com entrada no toque quando a confluência é forte, OB/FVG como POI (os mais importantes e recentes, máx. por lado), liquidity sweeps, painel de 4 colunas com sessões e nota A+/A/B/C, proteções, gestão do trade, alertas JSON para o bot e features para a IA |
| [`tradingview/NunoForex_SMC_Lab_v1.pine`](tradingview/NunoForex_SMC_Lab_v1.pine) | Versão anterior (referência) |
| [`docs/ANALISE_E_MELHORIAS.md`](docs/ANALISE_E_MELHORIAS.md) | Erros encontrados, o que muda na v9, como ler o painel e o método de teste |
| [`docs/HANDOVER_v9.md`](docs/HANDOVER_v9.md) | **Handover**: estado, estrutura do código, regras, riscos e próximos passos |
| [`docs/BOT_INTEGRACAO.md`](docs/BOT_INTEGRACAO.md) | Contrato dos alertas, dados para treino e arquitetura do bot (fase 2) |
| [`bot/alert_schema.json`](bot/alert_schema.json) | JSON Schema das mensagens de webhook |
| [`bot/param_space.json`](bot/param_space.json) | Inputs da estratégia (títulos exatos) e intervalos para otimização |
| [`bot/gen_param_space.py`](bot/gen_param_space.py) | Regenera o `param_space.json` a partir do `.pine` |
| [`bot/smc_rules.py`](bot/smc_rules.py), [`bot/test_smc_rules.py`](bot/test_smc_rules.py) | Réplica Python das regras-chave e os seus testes (`python3 bot/test_smc_rules.py`) |

## Começar
1. TradingView → Pine Editor → cola `NunoForex_SMC_Lab_v9.pine` → *Adicionar ao gráfico* (XAUUSD M15/M5 é o alvo principal; funciona também em forex, índices e cripto).
2. Propriedades → define a **comissão e o slippage do ativo** (o script vem com 0) e ativa o *Bar Magnifier* se a tua conta o permitir.
3. Segue o método em `docs/ANALISE_E_MELHORIAS.md`.
4. Para o bot: um alerta com "alert() function calls only" e o webhook (ver `docs/BOT_INTEGRACAO.md`).

Sempre que mudares inputs no `.pine`, corre `python3 bot/gen_param_space.py tradingview/NunoForex_SMC_Lab_v9.pine bot/param_space.json`.
