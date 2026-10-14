"""Réplica em Python das regras-chave do NunoForex SMC Lab v5.

Espelha as funções do .pine com o mesmo nome. Serve para testar a lógica fora do
TradingView e é a base da réplica completa da fase 2 (otimização rápida).
Convenção igual à do Pine: o lado de venda usa preços espelhados (-preço).
"""


def fvg(highs, lows, opens, closes, i, from_bar, atr, min_atr=0.2, need_disp=True, bull=True):
    """1.º FVG com as 3 velas em [from_bar, i]. Índices absolutos (0 = vela mais antiga).

    Compra: gap entre o máximo da vela 1 (x-2) e o mínimo da vela 3 (x).
    A cor das velas 1 e 3 é indiferente; com need_disp a vela do meio tem de
    fechar no sentido do movimento (deslocamento).
    Devolve (topo, base, barra_da_vela_1) ou None.
    """
    s = 1 if bull else -1
    hi = (lambda k: highs[k]) if bull else (lambda k: -lows[k])
    lo = (lambda k: lows[k]) if bull else (lambda k: -highs[k])
    for x in range(from_bar + 2, i + 1):
        gap = lo(x) - hi(x - 2)
        mid_ok = (not need_disp) or (closes[x - 1] * s > opens[x - 1] * s)
        if gap > 0 and gap >= min_atr * atr and mid_ok:
            return lo(x), hi(x - 2), x - 2
    return None


def zone_entry(top, bot, mode, wide_atr, atr):
    """Entrada na zona (preços espelhados): 1 borda · 2 meio · 0 auto (meio só se for larga)."""
    if mode == 2 or (mode == 0 and top - bot >= wide_atr * atr):
        return (top + bot) / 2
    return top


def in_discount(entry, leg_lo, leg_hi, required=True):
    """A entrada fica na metade de baixo (discount) do impulso [leg_lo, leg_hi]?"""
    return (not required) or (leg_hi > leg_lo and entry <= leg_lo + 0.5 * (leg_hi - leg_lo))


def pip_size(ticker, sym_type, mintick, manual=0.0):
    if manual > 0:
        return manual
    t = ticker.upper()
    if "XAU" in t:
        return 0.1
    if "XAG" in t:
        return 0.01
    if sym_type == "forex":
        return mintick * 10
    return mintick


def qty_step(sym_type, manual=0.0):
    if manual > 0:
        return manual
    return 0.0001 if sym_type == "crypto" else 1.0


def position_qty(equity, risk_pct, stop_dist, point_value, step):
    """Quantidade arredondada para baixo ao passo; None se pedir menos de 1 passo (trade recusado)."""
    raw = equity * risk_pct / 100 / (stop_dist * point_value)
    if raw < step:
        return None
    return (raw // step) * step


def grade(points):
    """Nota da entrada (igual a f_grade no .pine).

    points: dict com 12 booleanos: htf, bos, d1, ema, rsi, pd, ote, liq, zone, kz, no_news, vol.
    A+ : ≥ 10 pontos com HTF e P/D a favor · A : ≥ 8 com HTF ou D1 a favor · B : ≥ 6 · C : resto.
    """
    n = sum(1 for v in points.values() if v)
    if n >= 10 and points["htf"] and points["pd"]:
        return n, "A+"
    if n >= 8 and (points["htf"] or points["d1"]):
        return n, "A"
    if n >= 6:
        return n, "B"
    return n, "C"


def poi_step(direction, low, high, close, entry, armed_bar, bar, win, grade_rank, min_rank, react=True):
    """Um passo do monitor de um POI (igual ao bloco POI do .pine).

    Devolve (armed_bar, estado) com estado em: "espera", "a testar", "entra", "expirou".
    """
    reached = low <= entry if direction == 1 else high >= entry
    if armed_bar is None and reached:
        armed_bar = bar
    if armed_bar is None:
        return None, "espera"
    if bar - armed_bar >= win:
        return armed_bar, "expirou"
    reacted = (not react) or (close > entry if direction == 1 else close < entry)
    if reacted and grade_rank >= min_rank:
        return armed_bar, "entra"
    return armed_bar, "a testar"
