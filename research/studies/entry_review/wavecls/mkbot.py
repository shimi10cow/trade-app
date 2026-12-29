# 12/29 EURUSD-BT-* items (user: 「24 時間パターンと B と俺のイメージで差分があるところを何個かピックアップ、これやったらここで入るを出して」) — was: 12/28 EURUSD-ZY-* items (user: 「うだうだしてるだの、動きが速いだの、直近の。気になるところを上げて。いろんなカテゴリーで 100 ぐらい。今どっちのルールでも入らないやつ、
#  1.9 の方が遅くなるパターン。水平線の根拠とかは全部新しいルールで」): from the 4-year new-trigger runs (trign/ 0.5 ATR4, trign_m/ 1.9 ATR7) and zzfeat.json.
#  Ground lines are drawn from each entry's own record (gx, the runs' rules), not recomputed. Wording: ダウ転換で割る線＝出入口, ダブルの間＝ネック. Run from the scratchpad.
import os, json, re
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
strip_ = lambda s: re.sub(r'（[^）]*）', '', s).strip()
YS = (2010, 2013, 2017, 2023)
R = {n: {(e['v'], e['t0']): e for y in YS for e in json.load(open(f'{SP}/{d}/wide_{y}.json'))} for n, d in (('今', 'trign_m'), ('B', 'trigbot1'), ('イメージ', 'trigbot2'))}
LG = {}
for y in YS:
    for e in json.load(open(f'{SP}/trign_m/wide_{y}_diag.json'))['log']: LG.setdefault((e['v'], e['t0']), e)
FZ = {tuple(int(x) for x in k.split(',')): v for k, v in json.load(open(f'{SP}/zzfeat.json')).items()}
BK = {k: [tuple(x) for x in v] for k, v in json.load(open(f'{SP}/botkeys.json')).items()}
W7 = [('2010-04-09 23:00', 1), ('2010-09-13 10:00', 1), ('2010-11-04 05:00', 1), ('2013-09-17 04:00', 1), ('2013-10-29 19:15', -1), ('2017-04-11 16:30', 1), ('2023-07-12 20:45', 1)]
def near(s, v):
    t = int(pd.Timestamp(s).value // 60_000_000_000) + 15; ks = [k for k in set(LG) | set().union(*[set(r) for r in R.values()]) if k[0] == v and abs(k[1] - t) <= 60]
    return min(ks, key=lambda k: abs(k[1] - t)) if ks else None
G = [('入らなかった 7 件', [k for k in (near(s, v) for s, v in W7) if k], 7),
     ('B とイメージが同じ・今だけ違う', BK.get('B とイメージが同じ・今だけ違う', []), 4),
     ('今と B が同じ・イメージだけ違う', BK.get('今と B が同じ・イメージだけ違う', []), 5),
     ('今とイメージが同じ・B だけ違う', BK.get('今とイメージが同じ・B だけ違う', []), 3),
     ('3 つとも違う', BK.get('3 つとも違う', []), 2)]
def waves(te, v):
    now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = []
    for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        for vv in (v, -v):
            mv = [m for m in S[wtf] if m['vw'] == vv]
            k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
            for m in mv[k0:]:
                nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
                M.append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf=wtf, w=1, hl=hl))
    return M
def glns(gx, t0, tend):
    L = []
    for g in gx or []:
        tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'
        if 'p1' in g: L.append(dict(n=len(L) + 1, k='old', lab=g['k'], tf=tf, ta=g['t1'], pa=g['p1'], tb=g['t2'], pb=g['p2'], t0=g['t1'], t1=int(tend), br=0))
        else: ts = int(g.get('ev') or t0 - 2 * 1440); L.append(dict(n=len(L) + 1, k='hz', lab=f"{g['k']} {g['p']:.5f}", tf='H4', ta=ts, pa=g['p'], tb=int(tend), pb=g['p'], t0=ts, t1=int(tend), br=0))
    return L
lname = lambda nk: 'ネック' if nk['k'] == 'db' else '出入口'
out = []; seen = set(); n = 0
DEF = {'今': '24 時間の中で値段が一番安い所', 'B': '24 時間の中で線から一番下に出た所（TL は各足の時刻の値段と比べる）', 'イメージ': '一番新しい安値（最後の高値の後の安値）'}
for g, ks, k in G:
    ks = [x for x in ks if x not in seen]; ks = ks if g.startswith('入らなかった') else sorted(ks, key=lambda x: x[1]); P = ks if len(ks) <= k else [ks[round(i * (len(ks) - 1) / (k - 1))] for i in range(k)]
    print(g, len(ks), '→', len(P))
    for key in P:
        seen.add(key); n += 1; v = key[0]; side = '買い' if v > 0 else '売り'; t0 = key[1]
        xs = {tag: R[tag].get(key) for tag in R}; e = next((x for x in xs.values() if x), None); lg = LG.get(key, {}); fz = FZ.get(key, {})
        tend = int(max([x['te'] for x in xs.values() if x] + [t0]) + 4 * 60)
        if e: it = item3(n, e)
        else: it = dict(t=int(t0 + 30 * 60), s=v, items=[], ln=dict(ta=int(t0), pa=0, tb=int(t0), pb=0, t0=int(t0), t1=int(t0), br=0, pk='-', tf='M15', dow=True))
        it['t'] = int(tend); it['lns'] = glns((e or {}).get('gx') or fz.get('gx'), t0, tend); it['marks'] = []
        lv = (e or lg or fz).get('lv'); line = (e or lg or fz).get('line', '')
        if lv: it['marks'].append(dict(t=int(t0) - 15, p=round(lv, 5), txt='触れた', tf='M15', hl=-v))
        rows = [dict(k='組', c=[dict(t=g, s='w')])]
        for tag, x in xs.items():
            if not x: rows.append(dict(k=tag, c=[dict(t='この触れでは入らない', s='g'), dict(t=DEF[tag], s='n')])); continue
            nk = x['nk']; res = '2R 届いた' if x['mfe'] >= 2 else f"2R 届かず（最大 {x['mfe']:.1f}R）"
            it['lns'].append(dict(n=len(it['lns']) + 1, k='hz', lab=f'M15 {lname(nk)}（{tag}）', tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=tend, pb=nk['pn'], t0=nk['tn'] - 15, t1=tend, br=0))
            it['marks'] += [dict(t=int(x['te']) - 15, p=round(x['px'], 5), txt=f'ここで入る（{tag}）', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt=('底' if v > 0 else '山') + f'（{tag}）', tf='M15', hl=-v)]
            if nk.get('t1'): it['marks'].append(dict(t=nk['t1'] - 15, p=round(nk['p1'], 5), txt=('1 つ目の底' if v > 0 else '1 つ目の山') + f'（{tag}）', tf='M15', hl=-v))
            rows.append(dict(k=tag, c=[dict(t=f"{dts(x['te'])} {side}（{strip_(x['trig'])}）、{lname(nk)}で入る、損切り {x['Ra4']:.2f} ATR4 → {res}", s='g'), dict(t=DEF[tag], s='n')]))
        rows.append(dict(k='根拠', c=[dict(t=line, s='g')]))
        it['id'] = f"EURUSD-BT-{pd.Timestamp(int(t0) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(t0)
        it['pts'] = rows; it['marks'] += waves(int(t0), v); it['ln']['tf'] = 'M15'; it['q'] = it['text'] = it['kind'] = g
        out.append(it)
json.dump(out, open(f'{ER}/results/chk_bt_20261229.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
