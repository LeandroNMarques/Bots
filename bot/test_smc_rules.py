"""Testes das regras-chave da v7. Correr: python3 bot/test_smc_rules.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smc_rules import fvg, zone_entry, in_discount, pip_size, qty_step, position_qty, grade, poi_step  # noqa: E402


def test_fvg_colors_of_outer_candles_do_not_matter():
    # vela 1 vermelha, vela 2 verde forte, vela 3 vermelha: gap 1.10 → 1.30
    o = [1.20, 1.05, 1.60]
    c = [1.00, 1.55, 1.40]
    h = [1.10, 1.60, 1.65]
    l = [0.95, 1.00, 1.30]
    assert fvg(h, l, o, c, 2, 0, atr=0.5) == (1.30, 1.10, 0)


def test_fvg_requires_displacement_middle_candle():
    # mesmo gap, mas a vela do meio fecha em baixa → não é FVG com deslocamento
    o = [1.20, 1.55, 1.60]
    c = [1.00, 1.05, 1.40]
    h = [1.10, 1.60, 1.65]
    l = [0.95, 1.00, 1.30]
    assert fvg(h, l, o, c, 2, 0, atr=0.5) is None
    assert fvg(h, l, o, c, 2, 0, atr=0.5, need_disp=False) is not None


def test_fvg_bearish_mirrored():
    # FVG de venda: mínimo da vela 1 (2.00) acima do máximo da vela 3 (1.80), vela do meio em baixa
    o = [2.10, 2.00, 1.75]
    c = [2.05, 1.70, 1.70]
    h = [2.20, 2.02, 1.80]
    l = [2.00, 1.65, 1.60]
    top, bot, b = fvg(h, l, o, c, 2, 0, atr=0.5, bull=False)
    assert (round(-top, 5), round(-bot, 5), b) == (1.80, 2.00, 0)


def test_fvg_too_small_is_ignored():
    o = [1.00, 1.00, 1.10]
    c = [1.05, 1.12, 1.12]
    h = [1.06, 1.13, 1.14]
    l = [0.99, 0.99, 1.07]
    assert fvg(h, l, o, c, 2, 0, atr=1.0) is None  # gap 0.01 < 0.2 ATR


def test_zone_entry_auto_uses_mid_only_on_wide_zones():
    atr = 2.0
    assert zone_entry(102.0, 101.0, 0, 1.0, atr) == 102.0      # OB fina (0.5 ATR) → borda
    assert zone_entry(106.0, 100.0, 0, 1.0, atr) == 103.0      # OB larga (3 ATR) → 50%
    assert zone_entry(106.0, 100.0, 1, 1.0, atr) == 106.0      # borda forçada
    assert zone_entry(102.0, 101.0, 2, 1.0, atr) == 101.5      # 50% forçado


def test_discount_of_impulse():
    assert in_discount(104.0, 100.0, 110.0)          # 40% do impulso → discount
    assert not in_discount(106.0, 100.0, 110.0)      # 60% → premium, não compra
    assert in_discount(106.0, 100.0, 110.0, required=False)


def test_pip_size_multi_asset():
    assert pip_size("XAUUSD", "cfd", 0.001) == 0.1
    assert pip_size("XAGUSD", "cfd", 0.001) == 0.01
    assert abs(pip_size("EURUSD", "forex", 0.00001) - 0.0001) < 1e-12
    assert abs(pip_size("USDJPY", "forex", 0.001) - 0.01) < 1e-12
    assert pip_size("NAS100USD", "cfd", 0.1) == 0.1
    assert pip_size("EURUSD", "forex", 0.00001, manual=0.0001) == 0.0001


def test_qty_and_old_commission_bug():
    # EURUSD, 10 000 de capital, 1%, stop de 3 pips → ~333 333 unidades
    q = position_qty(10000, 1.0, 0.0003, 1.0, qty_step("forex"))
    assert 333000 <= q <= 333334
    old_commission = q * 0.175 * 2           # comissão fixa da v4 (pensada para o ouro), entrada + saída
    assert old_commission > 100000           # explica o −223 545 do print: era custo, não a estratégia


def test_crypto_fractional_qty():
    # BTC: 100 de risco com stop de 500 → 0.2 BTC; com passo 1 seria recusado
    assert position_qty(10000, 1.0, 500.0, 1.0, 1.0) is None
    assert abs(position_qty(10000, 1.0, 500.0, 1.0, qty_step("crypto")) - 0.2) < 1e-9


KEYS = ["htf", "bos", "d1", "ema", "rsi", "pd", "ote", "liq", "zone", "kz", "no_news", "vol"]


def _pts(false_keys=()):
    return {k: k not in false_keys for k in KEYS}


def test_grade_a_plus_needs_htf_and_pd():
    assert grade(_pts()) == (12, "A+")
    assert grade(_pts(["ote", "rsi"])) == (10, "A+")
    # 10 pontos mas contra o HTF → não é A+, fica A (D1 a favor)
    assert grade(_pts(["htf", "ote"])) == (10, "A")
    # 10 pontos mas em premium para uma compra → A
    assert grade(_pts(["pd", "ote"])) == (10, "A")


def test_grade_a_b_c():
    assert grade(_pts(["ote", "rsi", "vol", "kz"])) == (8, "A")
    assert grade(_pts(["htf", "d1", "ote", "rsi"])) == (8, "B")     # 8 pontos sem HTF nem D1
    assert grade(_pts(["ote", "rsi", "vol", "kz", "liq", "zone"])) == (6, "B")
    assert grade(_pts(["ote", "rsi", "vol", "kz", "liq", "zone", "ema"])) == (5, "C")


def test_poi_waits_until_price_reaches_entry():
    assert poi_step(1, 1.1010, 1.1030, 1.1020, 1.1000, None, 10, 3, 4, 3) == (None, "espera")


def test_poi_enters_on_touch_with_reaction_and_strong_grade():
    # toca 1.1000 (mínimo 1.0995) e fecha acima (1.1008) com nota A (rank 3) ≥ mínimo A
    assert poi_step(1, 1.0995, 1.1010, 1.1008, 1.1000, None, 10, 3, 3, 3) == (10, "entra")


def test_poi_needs_reaction_close():
    # tocou mas fechou abaixo da entrada → continua a testar
    assert poi_step(1, 1.0990, 1.1005, 1.0995, 1.1000, None, 10, 3, 4, 3) == (10, "a testar")
    # na vela seguinte reage → entra
    assert poi_step(1, 1.0992, 1.1012, 1.1006, 1.1000, 10, 11, 3, 4, 3) == (10, "entra")


def test_poi_weak_grade_does_not_enter_and_expires():
    assert poi_step(1, 1.0995, 1.1010, 1.1008, 1.1000, None, 10, 3, 2, 3) == (10, "a testar")   # nota B < A
    assert poi_step(1, 1.0995, 1.1010, 1.1008, 1.1000, 10, 13, 3, 4, 3) == (10, "expirou")    # passou a janela


def test_poi_sell_side():
    # POI de venda em 1.2000: máximo chega a 1.2004, fecha abaixo (1.1995) com A+
    assert poi_step(-1, 1.1990, 1.2004, 1.1995, 1.2000, None, 5, 3, 4, 3) == (5, "entra")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("ok ", t.__name__)
    print(f"{len(tests)} testes passaram")
