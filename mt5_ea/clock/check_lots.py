"""Lots of every clock EA and of every technical EA symbol on the REAL terminal, WITHOUT sending any order:  py -m mt5_ea.clock.check_lots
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
    print('クロック すべて OK' if not bad else f'クロック NG {bad} 件：クロックを動かさないこと'); return bad


def run_technical(b, cfg):
    """Every symbol of the current EAs: the lots for the app's risk with a stop 0.5 % away, checked by order_guard and by hand."""
    from mt5_ea.live import sizing
    from mt5_ea.live.broker import GUARD_MAX_LOSS
    from mt5_ea.live.registry import ADOPTED
    acc = b.account(); eq = float(acc['equity']); risk = float(cfg.get('base_risk', 0.01)); bad = 0
    print(f'\nテクニカル（リスク {risk:.2%}、損切りを値段の 0.5% 先に置いた場合）')
    print(f'{"銘柄":<8}{"ロット":>8}{"1ロットの量":>12}{"損切りの損 MT5":>16}{"手計算":>12}{"口座の%":>9}  結果')
    for s in sorted({e.symbol for e in ADOPTED}):
        try:
            ask = b.quote(s)[1]; dist = ask * 0.005; sp = b.spec(s); i = b.mt5.symbol_info(b.name(s))
            lots, money, note = sizing.lots_for(sp, eq, eq, risk, 1, 1, dist, min_lot=cfg.get('lot_mode') == 'min')
            small = lots <= 0; lots = lots or sp.volume_min
            hand = lots * i.trade_contract_size * dist * (b._fx(i.currency_profit, acc['currency']) or float('nan'))
            g = b.order_guard(s, 1, lots, ask, ask - dist, lots * sp.loss_per_lot(dist), None if small else GUARD_MAX_LOSS)
            ok = 0.95 < g / hand < 1.05 and (small or g <= max(risk * eq * 1.03, sp.volume_min * sp.loss_per_lot(dist) * 1.01)); bad += not ok
            print(f'{s:<8}{lots:>8g}{i.trade_contract_size:>12g}{g:>16,.0f}{hand:>12,.0f}{g / eq:>9.2%}  {"OK" if ok else "NG"}{"（最小ロットでも大きいので見送り）" if small else ""}')
        except Exception as ex: bad += 1; print(f'{s:<8}  NG {ex}')
    print('テクニカル すべて OK' if not bad else f'テクニカル NG {bad} 件'); return bad


def timing(b):
    """How long the steps take on this PC: the daily price tables (before any entry) and one order's preparation."""
    import time
    from mt5_ea.clock import clock as M, rules as R
    h = M.Clock(b, lambda: {}, Path(tempfile.gettempdir()) / 'clock_check_unused.json'); t = time.monotonic(); n = {s: len(h.bars(s, M.HISTORY_DAYS)) for s in R.SYMBOLS}
    print(f'\n1 日 1 回の価格データ（注文の前に済ませる）：{time.monotonic() - t:.1f} 秒、足の数 最小 {min(n.values()):,}（{min(n, key=n.get)}）')
    t = time.monotonic(); acc = b.account(); px = b.quote('GBPUSD')[1]; sp = b.spec('GBPUSD'); b.positions(set(M.KEY_OF), strict=True); h.yen_per_lot('GBPUSD', px)
    print(f'注文 1 回分の準備と検算：{time.monotonic() - t:.2f} 秒')
    q = b.server_now('USDJPY'); print(f'PC の時計 − 最後の値の時刻：{(pd.Timestamp.now("UTC") - M.to_utc([q])[0]).total_seconds():.0f} 秒（市場が動いている時に 0〜数秒なら正常。マイナスは PC の時計が遅れている）')


def main():
    from mt5_ea.clock.clock import load_json
    from mt5_ea.live.broker import MT5Broker
    b = MT5Broker()

    class ReadOnly:                                      # the terminal without order_send
        def __init__(self, m): self._m = m
        def __getattr__(self, k):
            if k == 'order_send': raise RuntimeError('check only: no orders')
            return getattr(self._m, k)
    b.mt5 = ReadOnly(b.mt5); cfg = load_json(os.environ['EA_CONFIG_FILE'], {})
    print('設定ファイル', '読めた' if cfg else '読めない・空（初期値で計算）'); x = run(b, cfg); y = run_technical(b, cfg); timing(b); raise SystemExit(1 if x or y else 0)


if __name__ == '__main__':
    main()
