# 12/31 exit1: あなた「11 通りで比べる」→ results/eu21c/exit1.md（読むだけ、回し直しなし）。
#  入り：10 通貨の枝（外す 1 番の後、H4 4波・6波 × H1 押し 2 回目以上、dup==1）。入る値段・最初の損切りは今の結果と同じ（px・sl）。
#  15 分足で 60 日まで追う。損切りは逆指値（触れたらその値段）。同じ足で損切りと利食いの両方に触れたら損切りを先。
#  トレーリング＝今の EA（mt5_ea/live/engine.py）と同じ：+act R に高値（売りは安値）が届いたら始め、足が閉じるたびに「その時までに確定した
#  一番新しいスイングの安値（売りは高値）−1 pip」が終値より下なら、損切りをそこへ上げる（下げない）。スイング＝ページのダウの点（dow_<SYM>_<TF>.json、確定した時刻で使う）。
#  A1・A2・A3：H1 のスイング、+1・+1.5・+2R から。B3・B4：A の一番いい act で H1、最大の伸びが +3R・+4R になったら M15 のスイングに変える。
#  C2・C3（× A1〜A3）：入った時までに確定した H4 の自分の向きの一番新しいスイング（4波なら 3波の高値、6波なら 5波の高値）まで 2R・3R 以上ある時だけ、そこで利食い。
import sys, json, bisect, numpy as np, pandas as pd; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0, SP)
from rvlib import server_to_jst_min
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('AUDUSD', 'au21c'), ", "").replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21'), ('CHFJPY', 'cf21')]"))
n4 = lambda e: own(e, 'H4').get('n') or 0
B = [e for e in AL if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]
SYMS = {'ユーロドル': 'EURUSD'}; DAYS = 60
def prep(sym):
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); X = m.resample('15min').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    J = server_to_jst_min(pd.DatetimeIndex(X.index)) + 15
    P = {}
    for tf in ('M15', 'H1', 'H4'):
        pv = sorted(json.load(open(f'{SP}/review/data/dow_{sym}_{tf}.json'))['piv'], key=lambda r: r[4])
        P[tf] = ([r[4] for r in pv], [(r[1], r[3]) for r in pv])
    return np.asarray(J), X.h.values, X.l.values, X.c.values, P, (0.01 if sym.endswith('JPY') else 0.0001)
def last(P, t, kind):
    T, V = P; j = bisect.bisect_right(T, t) - 1
    while j >= 0 and V[j][0] != kind: j -= 1
    return V[j][1] if j >= 0 else None
def sim(e, D, act, sw=None, tpr=None):
    J, h, l, c, P, pip = D; s = e['v']; px = e['px']; sl = e['sl']; R = e['R']
    ie = int(np.searchsorted(J, e['te'], 'right') - 1); end = int(np.searchsorted(J, e['te'] + DAYS * 1440, 'right'))
    tp = None
    if tpr:
        x = last(P['H4'], e['te'], s)
        if x is not None and s * (x - px) >= tpr * R: tp = x
    trail = False; mfe = 0.0
    for i in range(ie + 1, min(end, len(J))):
        if (l[i] <= sl) if s > 0 else (h[i] >= sl): return s * (sl - px) / R, J[i] - e['te'], 'stop'
        if tp is not None and ((h[i] >= tp) if s > 0 else (l[i] <= tp)): return s * (tp - px) / R, J[i] - e['te'], 'tp'
        mfe = max(mfe, s * ((h[i] if s > 0 else l[i]) - px) / R)
        if not trail and mfe >= act: trail = True
        if trail:
            tf = 'M15' if (sw is not None and mfe >= sw) else 'H1'
            v = last(P[tf], J[i], -s)
            if v is not None:
                v -= s * pip
                if (v < c[i]) if s > 0 else (v > c[i]): sl = max(sl, v) if s > 0 else min(sl, v)
    i = min(end, len(J)) - 1; return s * (c[i] - px) / R, J[i] - e['te'], 'time'
DATA = {nm: prep(SYMS.get(nm, nm)) for nm, _ in P}
def run(act, sw=None, tpr=None):
    return [(e, *sim(e, DATA[e['_s']], act, sw, tpr)) for e in B]
def stats(rs):
    r = np.array([x[1] for x in rs]); o = sorted(rs, key=lambda x: x[0]['te']); eq = np.cumsum([x[1] for x in o]); dd = float((np.maximum.accumulate(eq) - eq).max())
    return dict(n=len(r), tot=r.sum(), avg=r.mean(), win=(r > 0).mean(), dd=dd, hold=np.median([x[2] for x in rs]) / 1440, big=(r >= 3).mean(),
                a=np.mean([x[1] for x in rs if x[0]['yr'] <= 2014]), b=np.mean([x[1] for x in rs if x[0]['yr'] > 2014]),
                tp=np.mean([x[3] == 'tp' for x in rs]), tm=np.mean([x[3] == 'time' for x in rs]))
RES = {}
for nm, act in (('A1', 1.0), ('A2', 1.5), ('A3', 2.0)): RES[nm] = run(act)
best = max(('A1', 'A2', 'A3'), key=lambda k: stats(RES[k])['tot']); BA = {'A1': 1.0, 'A2': 1.5, 'A3': 2.0}[best]
for nm, sw in (('B3', 3.0), ('B4', 4.0)): RES[nm] = run(BA, sw=sw)
for a in ('A1', 'A2', 'A3'):
    for t in (2, 3): RES[f'C{t}×{a}'] = run({'A1': 1.0, 'A2': 1.5, 'A3': 2.0}[a], tpr=float(t))
o = ['# 決済の比べ（11 通り、10 通貨の枝、回し直しなし）', '', f"入り：{len(B)} 件。15 分足で 60 日まで。スプレッドは入れていない。B は A の中で合計が一番大きい {best} の始め方（+{BA}R）を使った。", '',
     '| 案 | 中身 | 合計 R | 1 件あたり R | 勝ち（+の割合） | +3R 以上の割合 | 一番大きい DD（R） | 持つ日数（中央） | 前半・後半（1 件あたり） | 利食い・60 日切れの割合 |', '|---|---|---|---|---|---|---|---|---|---|']
DESC = {'A1': '+1R から H1', 'A2': '+1.5R から H1', 'A3': '+2R から H1', 'B3': f'{best} → +3R で M15', 'B4': f'{best} → +4R で M15'}
for k, rs in RES.items():
    s = stats(rs); d = DESC.get(k) or f"{k.split('×')[1]} ＋ 3波の高値まで {k[1]}R 以上なら利食い"
    o.append(f"| {k} | {d} | {s['tot']:+.0f} | {s['avg']:+.3f} | {100*s['win']:.0f}% | {100*s['big']:.0f}% | {s['dd']:.0f} | {s['hold']:.1f} | {s['a']:+.3f}・{s['b']:+.3f} | {100*s['tp']:.0f}%・{100*s['tm']:.0f}% |")
o += ['', '## 通貨ごと（1 件あたり R）', '', '| 通貨 | 件数 | ' + ' | '.join(RES) + ' |', '|---|---|' + '---|' * len(RES)]
for nm, _ in P:
    o.append(f"| {nm} | {sum(1 for e in B if e['_s']==nm)} | " + ' | '.join(f"{np.mean([x[1] for x in rs if x[0]['_s']==nm]):+.2f}" for rs in RES.values()) + ' |')
open(f'{ER}/results/eu21c/exit1.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
json.dump({k: [[x[0]['_s'], x[0]['te'], x[0]['v'], round(x[1], 3), int(x[2]), x[3]] for x in rs] for k, rs in RES.items()}, open(f'{ER}/results/eu21c/exit1.json', 'w'))
