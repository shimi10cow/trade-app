# 12/28 EURUSD-ZZ-* items (user: 「0.5ATR4、1.9ATR、この差を見たい。成績どう変わるのか」): new M15 trigger, 4 years, highs/lows by 0.5 x ATR4 (trign/) vs the chart's
#  Dow points 1.9 x M15 ATR7 (trign_m/). Entries that differ between the two. Both lines and both entries drawn. Wording (12/28): ダウ転換で割る線＝出入口, ダブルの間＝ネック.
#  Run from the scratchpad (mkfull.py).
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
strip_ = lambda s: re.sub(r'（[^）]*）', '', s).strip()
YS = (2010, 2013, 2017, 2023)
TA = {(e['v'], e['t0']): e for y in YS for e in json.load(open(f'{SP}/trign/wide_{y}.json'))}
TB = {(e['v'], e['t0']): e for y in YS for e in json.load(open(f'{SP}/trign_m/wide_{y}.json'))}
K = json.load(open(f'{SP}/zzm_keys.json')); K = {k: [tuple(x) for x in v] for k, v in K.items()}
G = [('1.9 ATR7 の方が早く入った', K['early'], 17), ('1.9 ATR7 の方が遅く入った', K['late'], 26),
     ('0.5 ATR4 だけで入った（1.9 ATR7 では入らない）', K['aonly'], 25), ('1.9 ATR7 だけで入った（0.5 ATR4 では入らない）', K['bonly'], 20)]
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
lname = lambda nk: 'ネック' if nk['k'] == 'db' else '出入口'
out = []; n = 0
for g, ks, k in G:
    ks = sorted(ks, key=lambda x: x[1]); P = ks if len(ks) <= k else [ks[round(i * (len(ks) - 1) / (k - 1))] for i in range(k)]
    for key in P:
        n += 1; a, b = TA.get(key), TB.get(key); e = a or b; v = e['v']; side = '買い' if v > 0 else '売り'
        it = item3(n, e); it['lns'] = [l for l in it['lns'] if 'M15 ネック' not in l['lab']]; it['marks'] = []
        rows = [dict(k='組', c=[dict(t=g, s='w')])]
        for tag, x in (('0.5', a), ('1.9', b)):
            if not x: rows.append(dict(k=tag, c=[dict(t='同じ触れでは入らない', s='g')])); continue
            nk = x['nk']; res = '2R 届いた' if x['mfe'] >= 2 else f"2R 届かず（最大 {x['mfe']:.1f}R）"
            it['lns'].append(dict(n=len(it['lns']) + 1, k='hz', lab=f'M15 {lname(nk)}（{tag}）', tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=int(x['te'] + 3 * 60), pb=nk['pn'], t0=nk['tn'] - 15, t1=int(x['te'] + 3 * 60), br=0))
            it['marks'] += [dict(t=int(x['te']) - 15, p=round(x['px'], 5), txt=f'ここで入る（{tag}）', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt=('底' if v > 0 else '山') + f'（{tag}）', tf='M15', hl=-v)]
            rows.append(dict(k=tag, c=[dict(t=f"{dts(x['te'])} {side}（{strip_(x['trig'])}）、{lname(nk)}で入る、損切り {x['Ra4']:.2f} ATR4 → {res}", s='g')]))
        it['marks'].append(dict(t=int(e['t0']) - 15, p=round(e['lv'], 5), txt='触れた', tf='M15', hl=-v))
        rows.append(dict(k='根拠', c=[dict(t=e['line'], s='g')]))
        it['pts'] = rows; it['marks'] += waves(int(e['te']), v); it['ln']['tf'] = 'M15'; it['q'] = it['text'] = it['kind'] = g
        it['id'] = f"EURUSD-ZZ-{pd.Timestamp(int(e['t0']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"
        out.append(it)
    print(g, len(ks), '→', len(P))
json.dump(out, open(f'{ER}/results/chk_zz_20261228.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
