"""H4 Dow overlay for the review page replay (EURUSD 2003-2026, existing pivots/dow_trend, from dv1_dow.pkl).
piv: [id, kind(1 hi / -1 lo), anchor (JST min, bar open), price, known (JST min, close of the bar that confirms/relocates it)]
st : [known (JST min), trend (1/-1), protected price, protected anchor (JST min)]   -> review/data/dow_EURUSD.json"""
import sys, json, pickle, numpy as np, pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0, SP)
from rvlib import server_to_jst_min
DW = pickle.load(open('dv1_dow.pkl', 'rb'))['H4']; idx = DW['index']
J = server_to_jst_min(pd.DatetimeIndex(idx)); JC = server_to_jst_min(pd.DatetimeIndex(idx + pd.Timedelta(hours=4)))
piv = []; st = []
for e in DW['ev']:
    if e['machine'] == 'pivot':
        piv.append([int(e['pivot_id']), 1 if e['kind'] == 'hi' else -1, int(J[e['anchor']]), round(float(e['price']), 5), int(JC[e['idx']])])
    elif e.get('prot_price') is not None and e.get('trend') in ('up', 'down') and e['action'] not in ('BREAKOUT', 'REVERSAL'):
        st.append([int(JC[e['idx']]), 1 if e['trend'] == 'up' else -1, round(float(e['prot_price']), 5), int(J[e['prot_anchor']])])
piv.sort(key=lambda r: r[4]); st.sort(key=lambda r: r[0])
s = json.dumps({'piv': piv, 'st': st}, separators=(',', ':')); open(f'{SP}/review/data/dow_EURUSD.json', 'w').write(s)
print(len(piv), len(st), f'{len(s)/1e6:.2f} MB', piv[:2], st[:2])
