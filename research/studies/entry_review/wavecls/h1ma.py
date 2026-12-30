# 12/28 (user: 1時間足の 20 と 75。「クロスが起きて 75 の傾きが出始めてること、0 以上トレンド方向に」「チャートの位置も、20 より上なのか」
#  「クロスして 1 回目の押しか 2 回目の押しか」「今あるデータすべてフラグとして入れたい」): record only, no filter.
#  For every entry of results/<WNAME>/wide.json, from the last H1 bar closed at the entry (SMA of H1 closes, as on the page):
#   x  : 20 on the entry side of 75 (buy: 20 > 75)
#   sl : 75 now - 75 five bars ago, in the entry direction, >= 0
#   ok : x and sl
#   nb : H1 bars since 20 last crossed 75 into the entry side (None if x is false)
#   pos: entry price vs 20 / 75 in entry terms: 両方より上 / 間 / 両方より下
#   d20: (entry price - 20) in the entry direction, in H1 ATR14
#   pb : which pullback since the cross (x true): a pullback counts when an H1 low (sell: high) comes within 0.1 H1 ATR of 20 or past it,
#        after an H1 close on the entry side of 20 (the first one after the cross too). The pullback of the entry itself is read with the
#        M15 bars of the H1 bar still open at the entry. pb = n (this pullback is the n-th that reached 20), or 0 (this pullback did not
#        reach 20; npb = how many did before). b75: an H1 close past 75 against the entry since the cross.
#   pba: which pullback since the cross counting every pullback (H1 Dow pullback lows after the cross, confirmed by the entry) + 1
#  → results/<WNAME>/h1ma.json  {"te,v": {...}}
import json, os, sys, numpy as np, pandas as pd
SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
SP = '/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0, SP)
from rvlib import server_to_jst_min
ER = '/home/user/trade-app/research/studies/entry_review'; W = os.environ.get('WNAME', 'wide_std')
m = pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
def bars(rule, mins):
    X = m.resample(rule).agg(agg).dropna(); J = server_to_jst_min(pd.DatetimeIndex(X.index)) + mins
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return np.asarray(J), X.h.values, X.l.values, X.c.values, tr.rolling(14).mean().values
HJ, Hh, Hl, Hc, A1 = bars('1h', 60); MJ, Mh, Ml, Mc, _ = bars('15min', 15)
sma = lambda c, n: pd.Series(c).rolling(n).mean().values
M20, M75 = sma(Hc, 20), sma(Hc, 75)
P1 = json.load(open(f'{SP}/review/data/dow_{SYM}_H1.json'))['piv']; PT = np.array([r[4] for r in P1])
def lab(v, te, px):
    k = HJ.searchsorted(te, 'right') - 1
    d = v * (M20 - M75); x = bool(d[k] > 0); sl = float(v * (M75[k] - M75[k - 5])); a = A1[k]
    up20, up75 = v * (px - M20[k]) > 0, v * (px - M75[k]) > 0
    pos = '両方より上' if up20 and up75 else '両方より下' if not up20 and not up75 else '間'
    o = dict(x=x, sl10=float(v * (M75[k] - M75[k - 10]) / a), sl=sl / a, ok=bool(x and sl >= 0), pos=pos, d20=float(v * (px - M20[k]) / a), nb=None, pb=None, npb=None, b75=None)
    if not x: return o
    c = k
    while c > 0 and d[c - 1] > 0: c -= 1          # c = first bar on the entry side
    o['nb'] = int(k - c); o['cx'] = int(HJ[c])   # 12/28 for the charts: the close time of the first H1 bar after the cross
    ext = lambda i: Hl[i] if v > 0 else Hh[i]
    # 12/28 fix: a new pullback is armed only after a new push = an H1 high (sell: low) past the best since the cross, made after the
    #  last pullback (else price hugging 20 counted a pullback every bar, up to 40)
    top = lambda i: Hh[i] if v > 0 else Hl[i]
    armed, n, b75, best = False, 0, False, None
    for i in range(c, k + 1):
        if armed and v * (ext(i) - M20[i]) <= 0.1 * A1[i]: n += 1; armed = False
        elif best is None or v * (top(i) - best) > 0:
            if best is None: armed = v * (Hc[i] - M20[i]) > 0 and v * (ext(i) - M20[i]) > 0.1 * A1[i]
            else: armed = True
            best = top(i) if best is None or v * (top(i) - best) > 0 else best
        if best is not None and v * (top(i) - best) > 0: best = top(i)
        if v * (Hc[i] - M75[i]) < 0: b75 = True
    # the H1 bar still open at the entry: its M15 bars up to te, against the last closed 20
    i0, i1 = MJ.searchsorted(HJ[k], 'right'), MJ.searchsorted(te, 'right')
    if i1 > i0:
        e = Ml[i0:i1].min() if v > 0 else Mh[i0:i1].max()
        if armed and v * (e - M20[k]) <= 0.1 * a: n += 1; armed = False
    # 12/28 C (user: 「ダウでいいよ。C でいいよ。C で回して」): pba = which pullback since the cross by the Dow = H1 pullback lows
    #  (sell: highs; pivots of dow_EURUSD_H1, bar = HJ.searchsorted(t,'right')) made after the cross, each counted once an H1 close
    #  later went past the high before it (高値更新), + 1 for the pullback of the entry. dep = depth of every pullback, the entry's
    #  last: 届かない (low stayed more than 0.1 H1 ATR off 20) / 20 まで / 75 まで (within 0.1 ATR of 75 or past it).
    #  b20 = how many of the earlier pullbacks reached 20 (the B count, from the same pullbacks).
    def depth(i0, i1, e_now=None):
        r = '届かない'
        for i in range(i0, i1 + 1):
            if v * (ext(i) - M75[i]) <= 0.1 * A1[i]: return '75 まで'
            if v * (ext(i) - M20[i]) <= 0.1 * A1[i]: r = '20 まで'
        if e_now is not None:
            if v * (e_now - M75[k]) <= 0.1 * a: return '75 まで'
            if v * (e_now - M20[k]) <= 0.1 * a: r = '20 まで'
        return r
    pv = [r for r in P1[:PT.searchsorted(te, 'right')] if HJ.searchsorted(r[2], 'right') >= c]
    hp = max((top(i) for i in range(c, k + 1)), key=lambda z: v * z) if False else None
    bi = lambda r: int(HJ.searchsorted(r[2], 'right'))
    hp = None; last_hi_i = c; dep = []; start = c; pbx = []   # 12/28 pbx: each counted pullback (low time/price, the H1 bar that closed past the high before it)
    for r in pv:
        if bi(r) < start: continue   # 12/28 fix (found making the charts): a pivot before the bar that confirmed the last pullback belongs to that push, not a new one (pullbacks were counted twice)
        if r[1] == v:
            if hp is None or v * (r[3] - hp) > 0: hp = r[3]; last_hi_i = bi(r)
        elif hp is not None:
            j = bi(r); later = [i for i in range(j + 1, k + 1) if v * (Hc[i] - hp) > 0]
            if later: dep.append(depth(last_hi_i, later[0])); pbx.append(dict(t=r[2], p=float(r[3]), hi=float(hp), tb=int(HJ[later[0]]))); start = later[0]; hp = None
    if hp is None:   # no high pivot yet after the last break: the push high is the best H1 high since then
        hp = max((top(i) for i in range(start, k + 1)), key=lambda z: v * z); last_hi_i = max(range(start, k + 1), key=lambda i: v * top(i))
    i0, i1 = MJ.searchsorted(HJ[k], 'right'), MJ.searchsorted(te, 'right')
    e_now = (Ml[i0:i1].min() if v > 0 else Mh[i0:i1].max()) if i1 > i0 else None
    dep.append(depth(last_hi_i, k, e_now))
    seg = range(last_hi_i, k + 1); cur = min(seg, key=lambda i: v * ext(i)) if len(seg) else k
    o.update(pbx=pbx, cur=dict(i=int(HJ[cur]), p=float(ext(cur)), hi=float(hp)), pb=0 if armed else n, npb=n, b75=b75, pba=len(dep), dep=dep, b20=sum(d != '届かない' for d in dep[:-1]))
    return o
out = {}
for e in json.load(open(f'{ER}/results/{W}/wide.json')): out[f"{e['te']},{e['v']}"] = lab(e['v'], e['te'], e['px'])
json.dump(out, open(f'{ER}/results/{W}/h1ma.json', 'w'), ensure_ascii=False); print(W, len(out))
