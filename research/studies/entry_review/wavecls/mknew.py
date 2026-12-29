# 12/29 EURUSD-NW-* items (user: 「新しいやり方と古いやり方で比較できるように、両方ちゃんと表示」「ダブルボトムとかも不安になってきたから、いろんなパターンで、カテゴリーが分かるように 10 件ずつぐらい」):
#  古い = the current rule (LINESW=1: TL・両方は 0.5・24 時間で一番安い底、水平線だけは 2.2・一番新しい安値), 新しい = the same + BOTRESET=1 (TL の底を触れるたびに取り直す：触れた時からの一番安い安値、出入口は底より 0.5 ATR4 以上上の一番近い高値).
#  4 years (2010, 2013, 2017, 2023) from SP/sw4 and SP/sw4r. Each method's own 底, 1 つ目の底, 出入口／ネック, 入り and 損切り are drawn with its name. Run from the scratchpad.
import os, json, re, random
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
src = open(f'{ER}/wavecls/mkbot.py').read(); exec('def waves' + src.split('def waves')[1].split('lname = ')[0])
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
YS = (2010, 2013, 2017, 2023)
R = {n: {(e['v'], e['t0']): e for y in YS for e in json.load(open(f'{SP}/{d}/wide_{y}.json'))} for n, d in (('古い', 'sw4'), ('新しい', 'sw4r'))}
LG = {n: {} for n in R}
for n, d in (('古い', 'sw4'), ('新しい', 'sw4r')):
    for y in YS:
        for r in json.load(open(f'{SP}/{d}/wide_{y}_diag.json'))['log']: LG[n].setdefault((r['v'], r['t0']), r)
A, B = R['古い'], R['新しい']; K = set(A) | set(B)
dbl = lambda e: 'ダブル' in e['trig']; ok2 = lambda e: e['mfe'] >= 2
same = [k for k in K if k in A and k in B and A[k]['te'] == B[k]['te']]
G = [('A 新しいだけ入る・2R 届いた', [k for k in K if k in B and k not in A and ok2(B[k])]),
     ('B 新しいだけ入る・2R 届かず', [k for k in K if k in B and k not in A and not ok2(B[k])]),
     ('C 古いだけ入る', [k for k in K if k in A and k not in B]),
     ('D 両方入るが足が違う', [k for k in K if k in A and k in B and A[k]['te'] != B[k]['te']]),
     ('E 同じ所で入る・ダブルボトム／トップ', [k for k in same if dbl(B[k])]),
     ('F 同じ所で入る・ダウ転換', [k for k in same if not dbl(B[k])]),
     ('G 同じ所で入る・損切りが遠い（2 ATR4 以上）', [k for k in same if B[k]['Ra4'] >= 2])]
DEF = {'古い': '今の決まり：TL は 24 時間で一番安い安値を底、水平線だけは一番新しい安値を底', '新しい': 'TL は触れた時からの一番安い安値を底、出入口は底より 0.5 ATR4 以上上の一番近い高値（水平線は古いと同じ）'}
def glns(gx, t0, tend):
    L = []
    for g in gx or []:
        tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'
        if 'p1' in g: L.append(dict(n=len(L) + 1, k='old', lab=g['k'], tf=tf, ta=g['t1'], pa=g['p1'], tb=g['t2'], pb=g['p2'], t0=g['t1'], t1=int(tend), br=0))
        else: ts = int(g.get('ev') or t0 - 2 * 1440); L.append(dict(n=len(L) + 1, k='hz', lab=f"{g['k']} {g['p']:.5f}", tf='H4', ta=ts, pa=g['p'], tb=int(tend), pb=g['p'], t0=ts, t1=int(tend), br=0))
    return L
out = []; n = 0; seen = set(); random.seed(1229)
for g, ks in G:
    ks = sorted(k for k in ks if k not in seen); P = ks if len(ks) <= 10 else [ks[round(i * (len(ks) - 1) / 9)] for i in range(10)]
    print(g, len(ks), '→', len(P))
    for key in P:
        seen.add(key); n += 1; v, t0 = key; side = '買い' if v > 0 else '売り'; bt = '底' if v > 0 else '山'
        xs = {tag: R[tag].get(key) for tag in R}; e = xs['新しい'] or xs['古い']
        tend = int(max(x['te'] for x in xs.values() if x) + 6 * 60); it = item3(n, e); it['t'] = tend; it['lns'] = glns(e.get('gx'), t0, tend)
        it['marks'] = [dict(t=int(t0) - 15, p=round(e['lv'], 5), txt='触れた', tf='M15', hl=-v)]
        rows = [dict(k='組', c=[dict(t=g, s='w')])]
        sm = xs['古い'] and xs['新しい'] and xs['古い']['te'] == xs['新しい']['te'] and xs['古い']['nk']['tb'] == xs['新しい']['nk']['tb'] and xs['古い']['nk']['tn'] == xs['新しい']['nk']['tn']
        for tag, x in xs.items():
            if sm and tag == '新しい':
                rows.append(dict(k=tag, c=[dict(t='古いと同じ（底・出入口・入り・損切りが全部同じ）', s='g'), dict(t=DEF.get(tag, DEF['古い']), s='n')])); continue
            if sm: tag = '古い・新しい'
            if not x:
                lg = LG[tag].get(key); why = (lg or {}).get('why') or (lg or {}).get('trig') or '前の触れを待っていて見ていない'
                rows.append(dict(k=tag, c=[dict(t=f'この触れでは入らない（{why}）', s='g'), dict(t=DEF.get(tag, DEF['古い']), s='n')])); continue
            nk = x['nk']; nmk = 'ネック' if nk['k'] == 'db' else '出入口'; res = '2R 届いた' if ok2(x) else f"2R 届かず（最大 {x['mfe']:.1f}R）"
            it['lns'].append(dict(n=len(it['lns']) + 1, k='hz', lab=f'{nmk}（{tag}）', tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=tend, pb=nk['pn'], t0=nk['tn'] - 15, t1=tend, br=0))
            it['lns'].append(dict(n=len(it['lns']) + 1, k='hz', lab=f'損切り（{tag}）', tf='M15', ta=int(x['te']) - 15, pa=x['sl'], tb=tend, pb=x['sl'], t0=int(x['te']) - 15, t1=tend, br=0))
            it['marks'] += [dict(t=int(x['te']) - 15, p=round(x['px'], 5), txt=f'入る（{tag}）', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt=f'{bt}（{tag}）', tf='M15', hl=-v)]
            if nk.get('t1'): it['marks'].append(dict(t=nk['t1'] - 15, p=round(nk['p1'], 5), txt=f'1 つ目の{bt}（{tag}）', tf='M15', hl=-v))
            rows.append(dict(k=tag, c=[dict(t=f"{dts(x['te'])} {side}（{re.sub('^M15 ', '', x['trig'])}）、{nmk}で入る、損切り {x['Ra4']:.2f} ATR4 → {res}", s='g'), dict(t=DEF.get(tag, DEF['古い']), s='n')]))
        rows.append(dict(k='根拠', c=[dict(t=e['line'], s='g')]))
        it['id'] = f"EURUSD-NW{g[0]}-{pd.Timestamp(int(t0) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(t0)
        it['pts'] = rows; it['marks'] += waves(int(t0), v); it['ln']['tf'] = 'M15'; it['q'] = it['text'] = it['kind'] = g
        out.append(it)
json.dump(out, open(f'{ER}/results/chk_nw_20261229.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
