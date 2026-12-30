# 12/30 TL の格上げ（あなた「H4 で高値更新が起きたら、その H1 の TL は H4 で引ける。そこからは H4 の線として」「必ず 2 点とも H4、もしくは 2 点とも D1」「進め方：まず今ある入りの線の名前を付け直して効き方を見る」）
#  決め方：H1 の TL（ptl_EURUSD.json H1 の行 [出る, 消える, ta, pa, tb, pb, 向き, 割れ]）の 2 点が両方とも H4 のダウの点（買いなら安値、売りなら高値、同じ値段・同じ H4 足）で、
#  2 点目の後に H4 が高値更新（売りなら安値更新：2 点目より前の最後の H4 の高値を H4 の足が越える）した時から「推進TL H4」。H4 の TL → 日足も同じ（日足のダウの点・日足の高値更新）。
#  入りの時点（触れた t0）でもう格上げ済みかで付け直す。読むだけ（回し直しなし）。
import json, sys, numpy as np, pandas as pd, collections
import os; SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
SP = '/tmp/claude-0/s/784052288241/scratchpad'; R = '/home/user/trade-app/research/studies/entry_review/results/full20'
sys.path.insert(0, SP); from rvlib import server_to_jst_min
m = pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); B = {}
for tf, r in (('H1', '1h'), ('H4', '4h'), ('D1', '1D')):
    Y = m.resample(r).agg({'h': 'max', 'l': 'min'}).dropna(); B[tf] = (np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))), Y.h.values, Y.l.values)
PT = json.load(open(f'{SP}/review/data/ptl_{SYM}.json'))
DW = {tf: json.load(open(f'{SP}/review/data/dow_{SYM}_{tf}.json'))['piv'] for tf in ('H4', 'D1')}
TFM = {'H1': 60, 'H4': 240, 'D1': 1440}
def piv_at(tf, t):   # the Dow points known by t (a later row with the same id moves it)
    P = {}
    for x in DW[tf]:
        if x[4] <= t: P[x[0]] = x
    return sorted(P.values(), key=lambda x: x[2])
def lv_at(r, tf, t):
    J = B[tf][0]; ia, ib, it = J.searchsorted(r[2]), J.searchsorted(r[4]), J.searchsorted(t, 'right') - 1
    return r[5] if ib == ia else r[3] + (r[5] - r[3]) * (it - ia) / (ib - ia)
def up_time(r, tf, big, t, a4):
    """when the line r of tf counts as a line of the bigger TF big (None = not by t).
    Both points are Dow points of big (same side, price within max(3e-5, 0.02 ATR4) — the page's sources differ by a tick —, time within one bar of big; the point's place, not
    when the page's Dow file first showed it), and after the 2nd point a bar of big has gone past the swing between the two points (buy: the highest high between them = 高値更新)."""
    v = r[6]; side = -v; tol = max(3e-5, 0.02 * a4)
    J0 = B[big][0]; bi = lambda u: J0.searchsorted(u, 'right') - 1   # index of the bar of big that holds u (holidays make bars uneven)
    def same(ta, pa): return any(x[1] == side and abs(x[3] - pa) <= tol and abs(bi(x[2]) - bi(ta)) <= 1 for x in DW[big] if x[2] <= t)
    if not (same(r[2], r[3]) and same(r[4], r[5])): return None
    J, H, L = B[big]; ka, kb = J.searchsorted(r[2] - TFM[big]), J.searchsorted(r[4], 'right')
    if kb <= ka: return None
    sw = H[ka:kb].max() if v > 0 else L[ka:kb].min()
    x = H[kb:] if v > 0 else -L[kb:]; hit = np.nonzero(x > v * sw)[0]
    if not len(hit): return None
    tu = int(J[kb + hit[0]]) + TFM[big]   # the bar that made the new high has ended
    return tu if tu <= t else None
def big_line(e, big):
    """(b) an H4 (D1) line through two Dow points of big on the entry side (buy: lows, the 2nd higher), drawn once big has gone past the swing between them (高値更新),
    not closed through by big since, worth within 0.3 ATR4 of the touched level at t0. Points: the last 4 such Dow points before t0 (their place)."""
    t0, v, a4 = e['t0'], e['v'], e['a4']; side = -v; J, H, L = B[big]; C = None
    P = {}
    for x in DW[big]:
        if x[2] < t0: P[x[0]] = x
    pts = sorted((x for x in P.values() if x[1] == side), key=lambda x: x[2])[-4:]
    out = []
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            p, q = pts[i], pts[j]
            if v * (q[3] - p[3]) <= 0: continue   # buy line rises, sell line falls
            ka, kb = J.searchsorted(p[2]), J.searchsorted(q[2]); k1 = J.searchsorted(t0, 'right') - 1
            if kb <= ka or k1 <= kb: continue
            sw = H[ka:kb + 1].max() if v > 0 else L[ka:kb + 1].min(); x = H[kb + 1:k1] if v > 0 else -L[kb + 1:k1]; hit = np.nonzero(x > v * sw)[0]
            if not len(hit): continue
            kk = np.arange(kb + 1, k1); lv = p[3] + (q[3] - p[3]) * (kk - ka) / (kb - ka)
            lo = L[kb + 1:k1] if v > 0 else H[kb + 1:k1]   # wicks may poke through; a bar of big beyond the line by 0.3 ATR4 breaks it
            if (v * (lo - lv) < -0.3 * a4).any(): continue
            val = p[3] + (q[3] - p[3]) * (k1 - ka) / (kb - ka)
            if abs(val - e['lv']) <= 0.3 * a4: out.append((p, q, int(J[kb + 1 + hit[0]]) + TFM[big]))
    return out
def line_of(e, tf):
    """the line rows of tf this entry touched (same side, alive at t0, value within 0.3 ATR4 of the touched level)"""
    t0, v = e['t0'], e['v']; out = []
    for r in PT[tf]:
        if r[6] == v and r[0] <= t0 < r[1] and (not r[7] or r[7] > t0) and abs(lv_at(r, tf, t0) - e['lv']) <= 0.3 * e['a4']: out.append(r)
    return out
if __name__ == '__main__':
    A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep1.json'))}
    E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
    res = {}; C = collections.Counter()
    for e in E:
        ks = e['hk'].split('・'); new = []
        for k in ks:
            if k in ('推進TL H1', '推進TL H4'):
                tf, big = ('H1', 'H4') if k.endswith('H1') else ('H4', 'D1')
                rs = line_of(e, tf); ups = [up_time(r, tf, big, e['t0'], e['a4']) for r in rs]
                if any(u is not None for u in ups): new.append('推進TL ' + big); C[f'{tf}→{big}（線の 2 点が {big} の点）'] += 1; continue
                if big_line(e, big): new.append('推進TL ' + big); C[f'{tf}→{big}（同じ所に {big} の点 2 つの線）'] += 1; continue
                if not rs: C[f'{tf} 線が見つからない'] += 1
            new.append(k)
        res[f"{e['t0']},{e['te']},{e['v']}"] = '・'.join(sorted(set(new)))
    json.dump(res, open(f'{R}/tlup.json', 'w'), ensure_ascii=False); print(dict(C), len(E))
