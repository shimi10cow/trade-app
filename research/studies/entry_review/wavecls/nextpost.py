# 12/30 回し直しの後に足す記録（あなた「フラグ立てようねって言ってたやつ、全部立てといて」）。cwd = entry_review、WNAME = 回した名前。
#  rec.json {"t0,te,v": {...}}：
#   h1imp・h1ago：入る前の H1 24 本の中で 3 本以内に逆向きに動いた一番大きい幅（ATR4）と、その動きが終わってから入るまでの H1 の本数（wavecls/h1imp.py と同じ）
#   newhi：高値更新だけの入り（出入口・ネックが、その前 24 時間で一番高い高値、売りは一番安い安値。12/29 の数え方と同じ）
#  keep1.json：1 段目（fulltab.py の CUT1）を通った入り（入り足ごとに 1 件）
#  keep2a.json：keep1 から「H1 の TL だけ × 20 と 75 の開き 2.66 ATR 以上」を外した入り（TL の格上げ後の名前 hk で）。keep2a_old.json は格上げ前の名前 hk0 で。
import json, os, sys, numpy as np, pandas as pd
SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
W = os.environ['WNAME']; R = f'results/{W}'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
sys.path.insert(0, SP); from rvlib import server_to_jst_min
m = pd.read_pickle(f'{SP}/{SYM}_long_server.pkl')
X1 = m.resample('1h').agg({'h': 'max', 'l': 'min'}).dropna(); J1 = np.asarray(server_to_jst_min(pd.DatetimeIndex(X1.index))); H1, L1 = X1.h.values, X1.l.values
X15 = m.resample('15min').agg({'h': 'max', 'l': 'min'}).dropna(); J15 = np.asarray(server_to_jst_min(pd.DatetimeIndex(X15.index)) + 15); H15, L15 = X15.h.values, X15.l.values
A = json.load(open(f'{R}/all.json')); HS = json.load(open(f'{R}/h1state.json'))
key = lambda e: f"{e['t0']},{e['te']},{e['v']}"
def h1imp(e, NB=24, WN=3):
    v, a4 = e['v'], e['a4']; k1 = J1.searchsorted(e['te'] - 60, 'right') - 1; best, ago = 0.0, None
    for i in range(max(0, k1 - NB + 1), k1 + 1):
        for k in range(i, min(k1, i + WN - 1) + 1):
            d = (H1[i] - L1[k]) if v > 0 else (H1[k] - L1[i])
            if d > best: best, ago = d, k1 - k
    return round(float(best / a4), 2), (None if ago is None else int(ago))
def newhi(e):
    nk = e.get('nk')
    if not nk: return None
    v = e['v']; a = J15.searchsorted(nk['tn'] - 24 * 60); b = J15.searchsorted(nk['tn']); seg = H15[a:b] if v > 0 else L15[a:b]
    return bool(len(seg)) and bool(v * (nk['pn'] - (seg.max() if v > 0 else seg.min())) >= -1e-9)
rec = {}
for e in A:
    i, g = h1imp(e); rec[key(e)] = dict(h1imp=i, h1ago=g, newhi=newhi(e))
json.dump(rec, open(f'{R}/rec.json', 'w'))
CUT1 = lambda e: (e['ma'].get('x') and not e['ma'].get('ok')) or (e['ma'].get('x') and e['ma'].get('ok') and (e['lab'].get('H1', {}).get('own') or {}).get('ph') == '推進' and e['lab']['H1']['own']['n'] >= 7)
K1 = [e for e in A if e['dup'] == 1 and not CUT1(e)]
TLk = lambda s: s.startswith('推進TL')
isT = lambda hk: all(TLk(k) for k in hk.split('・')) and {k.split()[-1] for k in hk.split('・')} == {'H1'}
GAP = 2.6628476609046245   # 12/29 2 段目の境（d1w5.py が full20 の H1 の TL だけの入りの上 1/3 で出した値、表では 2.66）。回し直しでも同じ値を使う
gap = lambda e: (HS.get(f"{e['te']},{e['v']}") or {}).get('gap') or 0
K2 = [e for e in K1 if not (isT(e['hk']) and gap(e) >= GAP)]; K2o = [e for e in K1 if not (isT(e.get('hk0', e['hk'])) and gap(e) >= GAP)]
for n, L in (('keep1', K1), ('keep2a', K2), ('keep2a_old', K2o)): json.dump([[e['t0'], e['te'], e['v']] for e in L], open(f'{R}/{n}.json', 'w'))
print('all', len(A), 'keep1', len(K1), 'keep2a', len(K2), 'keep2a_old', len(K2o))
