# 12/26 (user): "n波狙い（仮）". After a correction wave (or while the opposite reading is at its 2nd wave), the next impulse is
# what a trade in that direction aims at. It starts when the lower timeframe's TL in the way breaks (down-trend push TL or
# up-trend correction TL for a buy; mirror for a sell); if no TL breaks, the lower timeframe's Dow turn is used.
# It goes back to the correction if the correction makes a new extreme afterwards. Nothing here decides an entry.
import os, sys, io, json, contextlib, re, numpy as np
sys.argv = ['x']
with contextlib.redirect_stdout(io.StringIO()): import dwave as W
TF = W.TF; LO = {'W1': 'D1', 'D1': 'H4', 'H4': 'H1'}[TF]; T = W.d1t; H = W.d1.h.to_numpy(); L = W.d1.l.to_numpy(); BL = W.BL
SP = W.SP
ptl = json.load(open(f'{SP}/review/data/ptl_EURUSD.json'))[LO]; ctl = json.load(open(f'{SP}/review/data/ctl_EURUSD.json'))[LO]
sig = []                                             # (time, dir, kind)
for r in ptl:
    if r[7]: sig.append((r[7], -r[6], 'tl', r[2:6]))
for r in ctl:
    if r[7]: sig.append((r[7], r[6], 'tl', r[2:6]))
st = json.load(open(f'{SP}/review/data/dow_EURUSD_{LO}.json'))['st']; prev = None
for r in st:
    if prev is not None and r[1] != prev: sig.append((r[0], r[1], 'dow', None))
    prev = r[1]
sig.sort(key=lambda x: x[0]); ST = np.array([s[0] for s in sig])
def first_sig(a, b, d):
    for k in range(int(ST.searchsorted(a)), int(ST.searchsorted(b))):
        if sig[k][1] == d: return sig[k]
    return None
PTS = []
def mark(s, d, txt):
    j = max(0, int(T.searchsorted(s[0], 'right')) - 1)
    PTS.append(dict(t=int(s[0]), d=d, p=float(L[j] if d > 0 else H[j]), txt=('買 ' if d > 0 else '売 ') + txt + ('（ダウ）' if s[2] == 'dow' else ''), ln=s[3], ltf=LO))
def aim(segs, end):
    out = []
    for i, g in enumerate(segs):
        t0 = g[0]; t1 = segs[i + 1][0] if i + 1 < len(segs) else end; v = g[1]; lab = g[2]
        if g[3] == 'c':
            m = re.search(r'(\d+)波（調整）', lab); n = int(m.group(1)) + 1; d = v; tag = f"{'上昇' if v > 0 else '下降'} {n}波狙い（仮）"
        elif g[3] == 'b' and lab.endswith('なら2波'):
            d = -v; tag = lab.split('／')[0] + '／' + ('下降' if v > 0 else '上昇') + ' 3波狙い（仮）'
        elif g[3] == 'w' and not lab.endswith('小さい押し'):
            s1 = first_sig(t0, t1, -v)
            if s1: mark(s1, -v, '1波狙い（逆張り）')
            out.append(g); continue
        else: out.append(g); continue
        a = t0
        while a < t1:
            s = first_sig(a, t1, d)
            if not s: out.append([a, v, lab, g[3]]); break
            out.append([a, v, lab, g[3]]) if s[0] > a else None
            # the correction extreme up to the signal; back to the correction if it is exceeded later
            i0, i1 = int(T.searchsorted(a)), int(T.searchsorted(s[0], 'right'))
            j0 = int(T.searchsorted(t0)); ext = (L[j0:i1].min() if d > 0 else H[j0:i1].max()) if i1 > j0 else None
            back = None
            for j in range(i1, int(T.searchsorted(t1))):
                if ext is not None and ((d > 0 and L[j] < ext) or (d < 0 and H[j] > ext)): back = int(T[j] + BL); break
            out.append([int(s[0]), v, tag + ('' if s[2] == 'tl' else '・ダウ'), 'a', d])
            mark(s, d, re.sub(r'^(上昇|下降) ', '', tag.split('／')[-1]).replace('（仮）', ''))
            if back is None: break
            a = back
    return out
if os.environ.get('WIN'):
    WIN = json.load(open(os.environ['WIN'])); A = json.load(open(f'{SP}/long20/wstate_{TF}_win.json'))
    R = []; P = []
    for s, w in zip(A, WIN): PTS.clear(); R.append(aim(s, w[1])); P.append(list(PTS))
    json.dump(R, open(f'{SP}/long20/wstate_{TF}_win_aim.json', 'w'), ensure_ascii=False)
    json.dump(P, open(f'{SP}/long20/aimpts_{TF}_win.json', 'w'), ensure_ascii=False)
else:
    S = json.load(open(f'{SP}/long20/wstate_{TF}.json')); R = aim(S, int(T[-1] + BL))
    json.dump(R, open(f'{SP}/long20/wstate_{TF}_aim.json', 'w'), ensure_ascii=False)
    json.dump(PTS, open(f'{SP}/long20/aimpts_{TF}.json', 'w'), ensure_ascii=False)
    from collections import Counter; print(Counter(p['txt'] for p in PTS).most_common(12))
    print(TF, len(S), '->', len(R), sum(1 for x in R if x[3] == 'a'), sum(1 for x in R if x[3] == 'a' and x[2].endswith('ダウ')))
    import pandas as pd
    for x in R[-30:]: print(pd.Timestamp(x[0] * 60, unit='s').strftime('%Y-%m-%d %H:%M'), x[2])
