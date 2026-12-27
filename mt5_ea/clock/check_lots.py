"""Lots of every clock EA on the REAL terminal, WITHOUT sending any order:  py -m mt5_ea.clock.check_lots
Same environment as main_clock. For each EA-symbol: the lots at the app's multiple, the multiple worked out independently, the loss at the stop by MT5
and by hand, and the answer of the two last checks (check_size, order_guard). Nothing here can open, change or close a position (order_send is replaced)."""
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def run(b, cfg):
    from mt5_ea.clock import clock as M, rules as R
    acc = b.account(); eq = float(acc['equity']); bad = 0
    print(f'口座 {acc["currency"]} 残高 {acc["balance"]:,.0f} 有効証拠金 {eq:,.0f}')
    print(f'{"EA":<14}{"設定":>6}{"ロット":>8}{"検算の倍率":>10}{"損切りの損 MT5":>16}{"手計算":>12}  結果')
    for ea, s in M.KEYS:
        c = ((cfg.get('clock') or {}).get('eas') or {}).get(ea) or {}; h = M.Clock(b, lambda: cfg, Path(tempfile.gettempdir()) / 'clock_check_unused.json')
        lev = float(c.get('lev', M.LEV[ea])) * M.FACTOR.get((ea, s), 1.0)
        try:
            bid, ask = b.quote(s); sp = b.spec(s); one = ask / sp.tick_size * sp.tick_value
            lots = round(min(int(lev * eq / one / sp.volume_step + 1e-9) * sp.volume_step, sp.volume_max), 8)
            if lots < sp.volume_min: print(f'{M.name(ea, s):<14}{lev:>6g}{"-":>8}  最小ロットに届かない（入らない）'); continue
            dist = ask * M.SL_NQ if s == R.NQ else (M.SL_PIPS_B if ea == 'B' else M.SL_PIPS) * R.pip(s)
            hand = lots * h.yen_per_lot(s, ask) * dist / ask; real = lots * h.yen_per_lot(s, ask) / eq
            h.check_size(s, lots, ask, lev, one, acc); g = b.order_guard(s, 1, lots, ask, ask - dist, lots * sp.loss_per_lot(dist), M.EQUITY_CAP)
            ok = 0.95 < g / hand < 1.05 and real <= lev * 1.03; bad += not ok
            print(f'{M.name(ea, s):<14}{lev:>6g}{lots:>8g}{real:>10.2f}{g:>16,.0f}{hand:>12,.0f}  {"OK" if ok else "NG"}')
        except Exception as ex: bad += 1; print(f'{M.name(ea, s):<14}{lev:>6g}  NG {ex}')
    print('すべて OK' if not bad else f'NG {bad} 件：クロックを動かさないこと'); return bad


def main():
    from mt5_ea.clock.clock import load_json
    from mt5_ea.live.broker import MT5Broker
    b = MT5Broker()

    class ReadOnly:                                      # the terminal without order_send
        def __init__(self, m): self._m = m
        def __getattr__(self, k):
            if k == 'order_send': raise RuntimeError('check only: no orders')
            return getattr(self._m, k)
    b.mt5 = ReadOnly(b.mt5); raise SystemExit(1 if run(b, load_json(os.environ['EA_CONFIG_FILE'], {})) else 0)


if __name__ == '__main__':
    main()
