"""Dow overlay for the review page replay, every timeframe (EURUSD 2003-2026, existing pivots / dow_trend; long TFs in chunks with warm-up).
piv: [id, kind(1 hi / -1 lo), anchor (JST min, bar open), price, known (JST min, close of the bar that confirms / relocates it)]
st : [known (JST min), trend (1/-1), protected price, protected anchor (JST min)]      -> review/data/dow_EURUSD_<TF>.json"""
import sys, json, numpy as np, pandas as pd
SP = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0, SP); sys.path.insert(0, '/home/user/trade-app')
SYM=__import__('os').environ.get('SYM','EURUSD')   # 12/30 通貨（初期 EURUSD）
from rvlib import server_to_jst_min
from research.env_recognition import dow_trend as DT
m = pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
FR = {'M15': (m.resample('15min').agg(agg).dropna(), 15), 'H1': (m.resample('1h').agg(agg).dropna(), 60), 'H4': (m.resample('4h').agg(agg).dropna(), 240)}
# 12/30: M15 was (m, 15) = the M5 bars themselves; the EURUSD M15 file in use matches 15-minute bars (68086 pivots, 13214 states), so 15-minute bars
D1 = m.resample('1D').agg(agg).dropna(); FR['D1'] = (D1 if __import__('os').environ.get('WKND') else D1[D1.index.dayofweek < 5], 1440)   # 12/31 WKND=1: keep weekend days (BTCUSD); default drops them
for tf in sys.argv[1:] or ['D1', 'H4', 'H1', 'M15']:
    df, mins = FR[tf]; n = len(df); chunk = 30000 if n > 40000 else n; warm = 3000
    J = server_to_jst_min(pd.DatetimeIndex(df.index)); JC = server_to_jst_min(pd.DatetimeIndex(df.index + pd.Timedelta(minutes=mins)))
    piv, st = [], []; s0 = 0; ck = 0
    while s0 < n:
        a = max(0, s0 - warm); b = min(n, s0 + chunk); r = DT.run(df.iloc[a:b], None)
        for e in r['all_events']:
            g = e['idx'] + a
            if not (s0 <= g < b): continue
            if e['machine'] == 'pivot':
                piv.append([ck * 1000000 + int(e['pivot_id']), 1 if e['kind'] == 'hi' else -1, int(J[e['anchor'] + a]), round(float(e['price']), 5), int(JC[g])])
            elif e['machine'] == 'major' and e.get('prot_price') is not None and e.get('trend') in ('up', 'down') and e['action'] not in ('BREAKOUT', 'REVERSAL'):
                st.append([int(JC[g]), 1 if e['trend'] == 'up' else -1, round(float(e['prot_price']), 5), int(J[e['prot_anchor'] + a])])
        s0 = b; ck += 1
    piv.sort(key=lambda r: r[4]); st.sort(key=lambda r: r[0])
    s = json.dumps({'tf': tf, 'piv': piv, 'st': st}, separators=(',', ':')); open(f'{SP}/review/data/dow_{SYM}_{tf}.json', 'w').write(s)
    print(tf, len(piv), len(st), f'{len(s)/1e6:.2f} MB', flush=True)
