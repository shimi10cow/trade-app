"""12/27 L1 (user: 「トレンドが走った後の古い線は使わない」): measure, for a 推進TL touch, how far the trend ran before the touch.
  ref   = the line's 2nd point, or for a gentle line under a broken steep one, the steep line's 2nd point
  runR  = (best price after ref, until the touch) − (price at ref), in H4 ATR      ← 「どれだけ走ったか」(distance)
  runL  = how far price went from the line itself after its 2nd point, in H4 ATR   (tl_family's run)
  legs  = new highs (buy) of the line's TF Dow after ref, confirmed before the touch ← 「何波走ったか」
  dur   = bars of the line's TF from ref to the touch
  tch   = touches of the line (low within 0.25 ATR of it, at least 4 bars apart) before the touch
  ang   = slope of this line / slope of the steep one (1 = same angle)
Labels from the user's answers (WF1・WT1・WF2・WT2) and the 20-year wide_cd touches (results/tl_family.json). Run from the scratchpad."""
import json, sys, numpy as np, pandas as pd, os
SP = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0, SP)
from rvlib import server_to_jst_min
ER = '/home/user/trade-app/research/studies/entry_review'
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); B = {}
for tf, rule, bar in (('H1', '1h', 60), ('H4', '4h', 240), ('D1', '1D', 1440)):
    Y = m.resample(rule).agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    if tf == 'D1': Y = Y[Y.index.dayofweek < 5]
    J = np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); pc = Y.c.shift()
    A = pd.concat([Y.h - Y.l, (Y.h - pc).abs(), (Y.l - pc).abs()], axis=1).max(axis=1).ewm(alpha=1 / 14).mean().values
    B[tf] = (J, Y.h.values, Y.l.values, A, bar)
PIV = {tf: sorted([r for r in json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['piv'] if r[4]], key=lambda r: r[2]) for tf in B}
def a4(t): J, h, l, A, _ = B['H4']; return A[max(0, J.searchsorted(t, 'right') - 2)]
def feat(tf, v, ln, t, steep=None):
    J, h, l, A, bar = B[tf]; ta, pa, tb, pb = ln
    a, b, k = J.searchsorted(ta), J.searchsorted(tb), J.searchsorted(t, 'right') - 1
    if k <= b or b <= a: return None
    sl = (pb - pa) / (b - a); val = lambda j: pa + sl * (j - a); A4 = a4(t)
    hi = h if v > 0 else -l; y = l if v > 0 else -h
    rt, rp = (steep[2], steep[3]) if steep else (tb, pb); r = J.searchsorted(rt)
    runR = float((hi[r:k].max(initial=-1e9) - v * rp) / A4) if k > r else 0.0
    runL = float(max(v * (hi[j] * v - val(j)) for j in range(b, k)) / A4) if k > b else 0.0
    hs = [p for p in PIV[tf] if p[1] == (1 if v > 0 else -1) and p[2] > rt and p[4] <= t]; legs = 0; top = v * rp
    for p in hs:
        if v * p[3] > top: legs += 1; top = v * p[3]
    tch = 0; last = -9
    for j in range(a, k):
        if abs(y[j] - v * val(j)) <= 0.25 * A[j] and j - last > 3: tch += 1; last = j
    ang = None
    if steep:
        a2, b2 = J.searchsorted(steep[0]), J.searchsorted(steep[2])
        if b2 > a2: ang = round(sl / ((steep[3] - steep[1]) / (b2 - a2)), 2)
    AT = A[k - 1]; run0 = float(hi[b:k].max(initial=-1e9) - v * pb); leg = float(hi[a:b + 1].max() - v * pa)   # own-TF ATR; the line's own leg (1st point to the best price before the 2nd)
    runRo = runR * A4 / AT; rel = run0 / leg if leg > 0 else 99; relR = runR * A4 / leg if leg > 0 else 99
    return dict(runR=round(runR, 2), runL=round(runL, 2), legs=legs, dur=int(k - r), tch=tch, ang=ang, runRo=round(runRo, 2), rel=round(rel, 2), relR=round(relR, 2),
                durL=int(k - b), span=int(b - a), age=round((k - b) / max(1, b - a), 2))
if __name__ == '__main__':
    NG = {'WF1-D1-2005-08-02', 'WF1-D1-2009-12-14', 'WF1-D1-2019-06-07', 'WF1-H4-2007-07-30', 'WF1-H4-2009-03-11', 'WF1-H4-2010-12-14', 'WF1-H4-2013-02-15',
          'WF1-H4-2016-11-03', 'WF1-H4-2021-05-08', 'WF2-H4-2005-12-22', 'WF2-H4-2004-07-22', 'WF2-H4-2012-01-19', 'WT1-H4-2013-02-16', 'WT1-H4-2022-07-25',
          'WT1-H4-2025-05-02', 'WT1-H4-2013-08-01', 'WT2-H1-2021-09-11', 'WF1-H4-2004-05-03', 'WT1-H4-2021-07-28'}
    K3 = {'WF1-H4-2004-05-03', 'WT1-H4-2021-07-28'}   # a cleaner steep line already broken (K3), not age
    SKIP = {'WT1-H4-2004-05-03', 'WF2-H4-2019-10-04'}   # entry NG for another reason / 「微妙」
    D = {}
    for l_ in open(f'{ER}/db/whynot_20261227e.jsonl'):
        try: y_ = json.loads(l_); D[y_['id']] = ((y_['data'].get('ans') or '') + ' ' + (y_['data'].get('note') or '')).strip()
        except Exception: pass
    IT = {}
    for f in ('chk_wf1.json', 'chk_wt1.json', 'chk_review_20261227.json'):
        for x in json.load(open(f'{ER}/results/{f}')): IT[x['id']] = x
    rows = []
    for k_, x in IT.items():
        tx = D.get(k_, ''); s = k_[7:24]
        if not tx or s in SKIP: continue
        if s in NG: lab = 'K3' if s in K3 else 'NG'
        elif tx.startswith('この線で入る') or tx.startswith('効いてる'): lab = 'OK'
        else: continue
        ln = x['lns'][0]; tf = ln['tf'] if ln.get('tf') in B else x['ln']['tf']
        st = [z for z in x['lns'][1:] if '急な線' in z.get('lab', '')]
        f_ = feat(tf, x['s'], (ln['ta'], ln['pa'], ln['tb'], ln['pb']), x['t'], (st[0]['ta'], st[0]['pa'], st[0]['tb'], st[0]['pb']) if st else None)
        if f_: rows.append(dict(id=s, lab=lab, tf=tf, **f_))
    json.dump(rows, open(f'{ER}/lines_l1/answers_feat.json', 'w'), ensure_ascii=False)
    print('答えた件', {l: sum(r['lab'] == l for r in rows) for l in ('OK', 'NG', 'K3')})
    def auc(key):
        ok = [r[key] for r in rows if r['lab'] == 'OK']; ng = [r[key] for r in rows if r['lab'] == 'NG']
        return sum((n > o) + 0.5 * (n == o) for n in ng for o in ok) / (len(ok) * len(ng))
    for key in ('runR', 'runRo', 'runL', 'rel', 'relR', 'legs', 'dur', 'durL', 'age', 'tch', 'span'): print(key, 'NG が大きい確率', round(auc(key), 2))
    for r in sorted(rows, key=lambda r: (r['lab'], r['rel'])): print(r['lab'], r['id'], r['tf'], 'rel', r['rel'], 'relR', r['relR'], 'runRo', r['runRo'], 'age', r['age'], 'legs', r['legs'], 'ang', r['ang'])
