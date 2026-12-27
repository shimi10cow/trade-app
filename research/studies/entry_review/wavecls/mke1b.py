# 12/27 E1 (user: 「俺が遅いと言った所は、もっと早く入れる M15 がある。そっちで入ったらいいのに。その差分がなぜか見たい。
#  追撃になっている中に、消すべきものが混ざっているのでは」).
#  Input: results/wide_e1d (= the standard wide population, E1DIAG=1): for each entry, the M15 triggers before it in the pullback
#  (from 12 h before the touch) and, for those a touch produced, why the code did not enter.
#  Items EURUSD-WE2-*: your 「遅い」 cases first, then entries with earlier triggers (the ones farthest from the first trigger first; half 2R reached).
# Run from the scratchpad.
import os, json, glob, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; SPD = '/tmp/claude-0/s/784052288241/scratchpad'
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
W_ = os.environ.get('E1DIR', 'wide_e1d'); E = json.load(open(f'{ER}/results/{W_}/wide.json'))
LOG = {}; PRE = {}
for fn_ in glob.glob(f'{SPD}/{W_}/wide_*_diag.json'):
    d_ = json.load(open(fn_))
    for r in d_['log']: LOG[(r['te'], r['v'])] = r
    PRE.update(d_['pre'])
ENT = {(e['te'], e['v']) for e in E}
def why(t, v, t0):
    if (t, v) in ENT: return 'ここで一度入っている（今の入りは 2 回目）'
    r = LOG.get((t, v))
    if r is None: return '触れた判定（1 時間ごと）が間に合わず、判断していない' if t >= t0 - 60 else 'まだ線・エリアに触れる前'
    return '条件はそろっていたが、後の絞りで落ちた' if r['ok'] else r['why']
rows = []
for e in E:
    if yr(e['te']) in HO: continue
    pre = [p for p in PRE.get(f"{e['te']}_{e['v']}", []) if p[0] < e['te'] and ((p[0], e['v']) in ENT or (p[0], e['v']) in LOG or p[0] >= e['t0'] - 60)]   # triggers before price reached the line/area are left out
    i1 = MJ.searchsorted(e['te'], 'right') - 1
    d = [(p, e['v'] * (Mc[i1] - Mc[MJ.searchsorted(p[0], 'right') - 1]) / e['a4']) for p in pre]
    rows.append((e, pre, d))
has = [r for r in rows if r[1]]
def g(Z):
    if not Z: return '0'
    f_ = lambda Y: f"{sum(e['mfe'] >= 2 for e in Y) / len(Y):.0%}" if Y else '-'
    return f"{len(Z)} 件 2R {f_(Z)}（偶 {f_([e for e in Z if yr(e['te']) % 2 == 0])}・奇 {f_([e for e in Z if yr(e['te']) % 2 == 1])}）"
print('入り', g([r[0] for r in rows]))
print('2 回目の入り（同じ押しで先に入っている）', g([r[0] for r in has if (r[2][0][0][0], r[0]['v']) in ENT]))
has2 = [r for r in has if (r[2][0][0][0], r[0]['v']) not in ENT]
print('先に入れなかったきっかけがあった', g([r[0] for r in has2]))
for a, b in ((-9, 0), (0, 0.5), (0.5, 1), (1, 99)): print(f'  そのきっかけより {a}〜{b} ATR4 先で入る', g([r[0] for r in has2 if a <= r[2][0][1] < b]))
print('先に M15 のきっかけがあった', g([r[0] for r in has]), '| なかった', g([r[0] for r in rows if not r[1]]))
for a, b in ((-9, 0), (0, 0.5), (0.5, 1), (1, 99)): print(f'  最初のきっかけより {a}〜{b} ATR4 先で入る', g([r[0] for r in has if a <= r[2][0][1] < b]))
from collections import Counter
C = Counter(why(r[2][0][0][0], r[0]['v'], r[0]['t0']) for r in has); print('最初のきっかけで入らなかった理由', C.most_common())
# your 「遅い」 cases (TF, date)
LATE = [('H1', '2003-09-10'), ('H1', '2003-11-04'), ('H1', '2018-04-27'), ('H1', '2023-07-27'), ('H1', '2025-10-28'), ('H4', '2025-12-23')]
day = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d')
pick = []
for tf, dd in LATE:
    c = [r for r in rows if abs(r[0]['te'] - pd.Timestamp(dd).value // 60_000_000_000 - 720) <= 2 * 1440 and f'推進TL {tf}' in r[0]['line']] or [r for r in rows if day(r[0]['te']) == dd]
    if c: pick.append((c[0], f'あなたが「遅い」と言った所（{tf}）'))
    else: print('見つからない', tf, dd)
rest = sorted([r for r in has if r not in [p[0] for p in pick] and r[2][0][1] >= 0.5], key=lambda r: -r[2][0][1])
ok = [r for r in rest if r[0]['mfe'] >= 2]; ng = [r for r in rest if r[0]['mfe'] < 2]
pick += [(r, '先にきっかけがあった所') for r in (ok[:7] + ng[:7])]
res = lambda e: '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
strip = lambda s: re.sub(r'（[^）]*）', '', s).strip()
out = []
for i, ((e, pre, d), kind) in enumerate(sorted(pick, key=lambda p: p[0][0]['te']), 1):
    x = item3(i, e); ck = {r['k'][:1]: r['c'][0]['t'] for r in x['pts'][1:]}
    x['marks'] = [m for m in x['marks'] if m.get('txt') != 'ここで入る'] + [dict(t=int(e['te']), p=float(e['px']), txt='今はここで入る', vw=e['v'])]
    for j, (p, dist) in enumerate(d, 1):
        k_ = MJ.searchsorted(p[0], 'right') - 1
        x['marks'].append(dict(t=int(p[0]), p=float(Mc[k_]), txt=f'きっかけ{j}', vw=e['v']))
    side = '買い' if e['v'] > 0 else '売り'
    pts = [dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip(e['trig'])}）→ {res(e)}", s='g')]),
           dict(k='根拠', c=[dict(t=strip(ck.get('3', e['line'])), s='g')])]
    for j, (p, dist) in enumerate(d, 1):
        pts.append(dict(k=f'きっかけ{j}', c=[dict(t=f"{dts(p[0])} {strip(p[1])}・入りより {dist:.1f} ATR4 手前。入らなかった理由：{why(p[0], e['v'], e['t0'])}", s='w')]))
    if not d: pts.append(dict(k='先のきっかけ', c=[dict(t='なし（この押しで最初の M15 のきっかけで入っている）', s='g')]))
    pts += [dict(k='方向', c=[dict(t=strip(ck.get('1', '')).replace('ダウ ', ''), s='g')]),
            dict(k='波の位置', c=[dict(t=strip(ck.get('2', '')), s='g')])]
    x['pts'] = pts
    x['id'] = f"EURUSD-WE2-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; x['q'] = x['text'] = x['kind'] = kind
    out.append(x)
json.dump(out, open(f'{ER}/results/' + os.environ.get('E1OUT', 'chk_e1b_20261227.json'), 'w'), ensure_ascii=False); print('出す', len(out))
