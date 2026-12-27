"""Entry-area review artifact: 5 years of XM candles per symbol (D1 / H4 / H1 / M15), compact (report.enc_bars)."""
import sys, json, os; sys.path.insert(0, '/home/user/trade-app')
import pandas as pd
from mt5_ea.live.report import enc_bars
SP = os.environ.get('REVIEW_SP', '.')
def load(sym):
    fs = [f'{SP}/xmbars/{sym}_M15.csv.gz', f'{SP}/bb/{sym}_M15.csv.gz']
    xs = []
    for f in fs:
        if os.path.exists(f):
            m = pd.read_csv(f); m.columns = ['t', 'o', 'h', 'l', 'c'] + list(m.columns[5:]); m['t'] = pd.to_datetime(m.t); xs.append(m[['t', 'o', 'h', 'l', 'c']])
    m = pd.concat(xs).drop_duplicates('t', keep='last').sort_values('t')
    return m[m.t >= pd.Timestamp('2018-12-01')].set_index('t')
START = '2021-12-01'
DIG = lambda s: 3 if s.endswith('JPY') else (2 if s in ('GOLD', 'US30', 'US500', 'US100', 'JP225', 'BTCUSD') else (3 if s == 'SILVER' else 5))
for sym in sys.argv[1:]:
    m = load(sym); dig = DIG(sym); o = {'sym': sym, 'dig': dig, 'start': START, 'from': {}, 'to': str(m.index[-1])[:16]}
    # 2026-12-19 (user): the review starts 5 years back (START); each timeframe also has history before it, as in live analysis
    for tf, rule, frm in (('M15', None, '2021-10-01'), ('H1', '1h', '2021-06-01'), ('H4', '4h', '2020-12-01'), ('D1', '1D', '2018-12-01')):
        x = m[m.index >= pd.Timestamp(frm)]
        x = x if rule is None else x.resample(rule, label='left', closed='left').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
        o[tf] = enc_bars(x, dig); o['from'][tf] = str(x.index[0])[:10]
    s = json.dumps(o, separators=(',', ':'))
    open(f'{SP}/review/data/{sym}.json', 'w').write(s); print(sym, o['from'].get('D1'), o['to'], f'{len(s)/1e6:.2f} MB', len(o['M15'][0]))
