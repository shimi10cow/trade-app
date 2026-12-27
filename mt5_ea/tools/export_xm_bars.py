"""Export 1-minute and 15-minute bars (with spread) from MT5 for research (2026-12). Read-only: no orders, no account data is written.

    python -m mt5_ea.tools.export_xm_bars --path "C:\\Program Files\\XMTrading MT5\\terminal64.exe" --check   # symbols and settings only
    python -m mt5_ea.tools.export_xm_bars --path "..."                                                       # everything in PLAN

Writes research/data/xm_bars/<NAME>_M1_<YYYY-MM>.csv.gz and <NAME>_M15_<YYYY>.csv.gz
(time, open, high, low, close, tick_volume, spread; broker time, spread in points) and manifest.json (broker symbol, bars / first / last
per file, contract facts). Reads from the newest period backwards and stops a symbol after 3 empty periods in a row (= no older history).
Finished past periods are skipped when run again, so it can be stopped and restarted.
The terminal's 'Max bars in chart' must be Unlimited, or old periods come back empty.
"""
import argparse
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'research' / 'data' / 'xm_bars'
DEFAULT_PATH = r'C:\Program Files\XMTrading MT5\terminal64.exe'
NAMES = ['USDJPY', 'EURUSD', 'GBPUSD', 'AUDUSD', 'USDCHF', 'EURJPY', 'GBPJPY', 'EURGBP', 'EURAUD', 'US100']
PLAN = [('M1', ['USDJPY'], '2011-01'), ('M1', ['EURUSD', 'USDCHF', 'US100'], '2024-10'), ('M15', NAMES, '2011-01')]   # (timeframe, names, from)
BASES = {'US100': ['US100Cash', 'US100']}
SUFFIXES = ['#', '']                      # KIWAMI first, then Standard
SPEC = ['digits', 'point', 'trade_contract_size', 'volume_min', 'volume_step', 'spread', 'spread_float', 'swap_mode', 'swap_long',
        'swap_short', 'swap_rollover3days', 'currency_base', 'currency_profit']
COLS = ['time', 'open', 'high', 'low', 'close', 'tick_volume', 'spread']
UTC = timezone.utc


def periods(tf, start):
    """Newest first: (key, start, end). M1 by month, M15 by year."""
    now = datetime.now(UTC)
    y, m = map(int, start.split('-'))
    out = []
    if tf == 'M15':
        for yy in range(y, now.year + 1):
            out.append((str(yy), datetime(yy, 1, 1, tzinfo=UTC), datetime(yy + 1, 1, 1, tzinfo=UTC)))
    else:
        while (y, m) <= (now.year, now.month):
            n = (y + m // 12, m % 12 + 1)
            out.append((f'{y}-{m:02d}', datetime(y, m, 1, tzinfo=UTC), datetime(*n, 1, tzinfo=UTC)))
            y, m = n
    return out[::-1]


def resolve(mt5, name, suffixes):
    for suffix in suffixes:
        for base in BASES.get(name, [name]):
            if mt5.symbol_info(base + suffix) is not None and mt5.symbol_select(base + suffix, True):
                return base + suffix
    return None


def fetch(mt5, sym, tf, start, end, wait=2.0, tries=8):
    """The first call only starts the download, so ask again until two answers in a row have the same length."""
    last = -1
    got = None
    for _ in range(tries):
        got = mt5.copy_rates_range(sym, getattr(mt5, 'TIMEFRAME_' + tf), start, end - timedelta(seconds=1))
        n = 0 if got is None else len(got)
        if n and n == last:
            break
        last = n
        time.sleep(wait)
    if got is None or len(got) == 0:
        return None
    d = pd.DataFrame(got).drop_duplicates('time').sort_values('time')
    d['time'] = pd.to_datetime(d.time, unit='s')
    return d[COLS]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--path', default=DEFAULT_PATH, help='terminal64.exe of a logged-in MT5')
    ap.add_argument('--suffix', default=None, help="force one suffix, e.g. '#' or '' (default: '#' if every symbol has it, else none)")
    ap.add_argument('--check', action='store_true', help='only print the symbols and settings, write nothing')
    ap.add_argument('--wait', type=float, default=2.0)
    a = ap.parse_args(argv)
    import MetaTrader5 as mt5
    if not mt5.initialize(a.path):
        raise SystemExit(f'MT5 initialize failed: {mt5.last_error()}')
    try:
        info = mt5.terminal_info()
        if info is not None and info.maxbars < 10_000_000:
            print(f"WARNING: 'Max bars in chart' is {info.maxbars}. Set it to Unlimited and restart this MT5, or old periods will be empty.", flush=True)
        # one account type for every symbol: mixing them would mix spreads
        for suffixes in ([a.suffix] if a.suffix is not None else SUFFIXES):
            syms = {n: resolve(mt5, n, [suffixes]) for n in NAMES}
            if all(syms.values()):
                break
        print('symbols:', syms, flush=True)
        missing = [n for n, s in syms.items() if s is None]
        if missing:
            raise SystemExit(f'NOT FOUND: {missing}')
        if a.check:
            return
        OUT.mkdir(parents=True, exist_ok=True)
        mf = OUT / 'manifest.json'
        man = json.loads(mf.read_text(encoding='utf-8')) if mf.exists() else {}
        now = datetime.now(UTC)
        for tf, names, start in PLAN:
            for name in names:
                sym = syms[name]
                e = man.setdefault(name, {'symbol': sym, 'files': {}})
                if e['symbol'] != sym:
                    raise SystemExit(f"{name}: earlier files came from {e['symbol']}, now {sym}. Use --suffix to keep one account type.")
                si = mt5.symbol_info(sym)
                e['spec'] = {k: getattr(si, k, None) for k in SPEC}
                empty = 0
                for key, s, t in periods(tf, start):
                    k = f'{tf}_{key}'
                    f = OUT / f'{name}_{k}.csv.gz'
                    if f.exists() and e['files'].get(k, {}).get('complete'):
                        empty = 0
                        continue
                    d = fetch(mt5, sym, tf, s, t, a.wait)
                    if d is None:
                        empty += 1
                        e['files'][k] = dict(bars=0, error=str(mt5.last_error()))
                    else:
                        empty = 0
                        d.to_csv(f, index=False, compression='gzip')
                        e['files'][k] = dict(bars=len(d), first=str(d.time.iat[0]), last=str(d.time.iat[-1]), complete=t <= now)
                    print(sym, k, e['files'][k], flush=True)
                    mf.write_text(json.dumps(man, indent=1, ensure_ascii=False), encoding='utf-8')
                    if empty == 3:
                        break
        print('\nSUMMARY (oldest first bar per symbol)')
        for tf, names, _ in PLAN:
            for name in names:
                h = [v for k, v in man[name]['files'].items() if k.startswith(tf + '_') and v['bars']]
                print(f"{man[name]['symbol']} {tf}: {sum(v['bars'] for v in h)} bars, {min((v['first'] for v in h), default='none')} .. {max((v['last'] for v in h), default='none')}")
    finally:
        mt5.shutdown()


if __name__ == '__main__':
    main()
