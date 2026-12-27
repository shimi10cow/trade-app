"""Shared loaders for the entry-area review: EA trades per symbol (backtests in <dir>/), the user's areas (db dump), bars."""
import sys, json, glob, os, pandas as pd, numpy as np
sys.path.insert(0, '/home/user/trade-app')
from mt5_ea.live.report import server_to_jst_min
SP = os.path.dirname(os.path.abspath(__file__))
DIRS = {'EURUSD': 'eu5', 'GBPUSD': 'gu5'}
def trades(sym):
    d = f'{SP}/{DIRS[sym]}'; T = pd.read_pickle(f'{d}/trades.pkl'); T['key'] = T.key.str.split('@').str[0]; T['src'] = '本番'
    for f in glob.glob(f'{d}/trades_x*.pkl'):            # other symbols' rules run on this symbol (research only); D* = same rules as here
        X = pd.read_pickle(f); X = X[~X.key.str.startswith('D')]; X['src'] = '研究（' + f.split('trades_x')[1][:-4] + 'のルール）'; T = pd.concat([T, X])
    T = T[(T.R == T.R) & (T.t >= '2021-12-01')].reset_index(drop=True); T['tj'] = server_to_jst_min(T.t); return T
def areas(sym):
    auto = {}
    try: auto = json.load(open(f'{SP}/review/data/auto_{sym}.json'))
    except FileNotFoundError: pass
    A = []
    for f in glob.glob(f'{SP}/dbdump/areas/{sym}-*.json'):
        o = json.load(open(f)); o = o.get('data', o)['objs']
        for x in o:
            if x['type'] in ('eb', 'es'):
                t2 = x.get('t2', x['t1']); A.append(dict(id=x['id'], s=1 if x['type'] == 'eb' else -1, a=min(x['t1'], t2), b=max(x['t1'], t2),
                    lo=min(x['p1'], x.get('p2', x['p1'])), hi=max(x['p1'], x.get('p2', x['p1'])), typ=auto.get(x['id'], {}).get('type', '?')))
    return sorted(A, key=lambda a: a['a'])
def bars(sym):
    m = pd.read_csv(f'{SP}/{DIRS[sym]}/{sym}.csv', parse_dates=['t']).set_index('t'); return m
