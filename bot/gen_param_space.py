# Gera bot/param_space.json a partir dos inputs do .pine (títulos exatos do TradingView).
# Uso: python3 bot/gen_param_space.py tradingview/NunoForex_SMC_Lab_v9.pine bot/param_space.json
import re, json, sys
src = open(sys.argv[1], encoding="utf-8").read()
groups = dict(re.findall(r'^(G\d) = "(.*)"$', src, re.M))
pat = re.compile(r'^(\w+)\s*=\s*input\.(\w+)\((.*)\)\s*$', re.M)
# intervalos sugeridos para otimização (só os que fazem sentido otimizar)
opt = {
 "fvgMinIn": [0.1, 0.5, 0.05], "obWideIn": [0.5, 2.0, 0.25], "fvgWideIn": [0.5, 2.0, 0.25], "dispIn": [0.8, 2.0, 0.2],
 "htfIn": ["60", "240", "D"], "htfLenIn": [2, 5, 1], "volLoIn": [0, 30, 10], "volHiIn": [80, 100, 5],
 "minScoreIn": [0, 80, 10], "maxTrIn": [0, 4, 1], "maxDayLossIn": [0, 4, 1], "maxStreakIn": [0, 3, 1],
 "nTpIn": [1, 4, 1], "tp1RIn": [1.0, 4.0, 0.5], "tp1PIn": [25, 75, 25], "tp2RIn": [2.0, 5.0, 0.5], "tp2PIn": [10, 50, 10], "tp3RIn": [3.0, 6.0, 0.5], "tp3PIn": [10, 50, 10], "tp4RIn": [4.0, 8.0, 1.0], "retOffIn": [0.0, 0.3, 0.05], "retSlIn": [0.5, 2.0, 0.25], "beRIn": [0.5, 2.0, 0.25],
 "trailStartIn": [1.0, 3.0, 0.5], "trailAtrIn": [1.0, 4.0, 0.5], "timeStopIn": [0, 96, 12],
 "bufIn": [0.0, 0.5, 0.05], "minRiskIn": [0.2, 1.0, 0.1], "maxRiskIn": [3.0, 8.0, 1.0],
 "swingIn": [3, 10, 1], "intLenIn": [2, 5, 1], "tolEqIn": [0.1, 0.5, 0.05], "expIn": [10, 60, 10], "poiWinIn": [1, 6, 1],
}
skip_types = {"color"}
fixed = {"winIn", "showTrades", "showExits", "pipIn", "zoneLifeIn", "aheadHIn", "showConfIn", "confPosIn", "confSizeIn", "showPdIn", "pdOffIn", "pendModeIn", "botKeyIn", "alertFmtIn", "showZones", "showLvl", "news1In", "news2In", "fromIn", "toIn", "riskIn", "qtyStepIn"}
out = []
for var, typ, args in pat.findall(src):
    if typ in skip_types: continue
    m = re.match(r'\s*(.+?),\s*"([^"]*)"', args)
    default, title = m.group(1), m.group(2)
    g = re.search(r'group = (G\d)', args)
    o = re.search(r'options = \[(.*?)\]', args)
    item = {"var": var, "title": title, "group": groups.get(g.group(1)) if g else None, "type": typ}
    if typ == "bool": item["default"] = default == "true"
    elif typ in ("int", "float"): item["default"] = float(default) if typ == "float" else int(default)
    elif typ == "time": item["default"] = default
    else: item["default"] = default.strip('"')
    if o: item["options"] = re.findall(r'"([^"]*)"', o.group(1))
    if var in fixed: item["optimize"] = False
    elif var in opt:
        r = opt[var]
        item["optimize"] = True
        item["search"] = {"values": r} if isinstance(r[0], str) else {"min": r[0], "max": r[1], "step": r[2]}
    elif typ in ("bool", "string"): item["optimize"] = True
    else: item["optimize"] = False
    out.append(item)
doc = {"strategy": "NunoForex SMC Lab v9", "pine_file": "tradingview/NunoForex_SMC_Lab_v9.pine",
       "note": "Títulos exatamente como aparecem nas definições do TradingView. Gerado a partir do .pine; não editar à mão os títulos.",
       "inputs": out}
json.dump(doc, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(out), "inputs")
