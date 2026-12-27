# 12/27 (user: 「1時間の 7 波の中から先の入り。ずれている入りが混ざっている可能性もあるから見ていきたい」): entries of wide_ld whose
#  1時間 own view is 7波の中 or later. Items EURUSD-WH7-*: 6 from 7波の中, 5 from 8波の中, 5 from 9 以上, mixed 2R yes/no. Run from the scratchpad.
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import vnow, pagetime
ER = '/home/user/trade-app/research/studies/entry_review'
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
E = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_ld/wide.json'))}
LB = json.load(open(f'{ER}/results/wide_ld/labels.json'))
nn = lambda s: 'なし' if not s else f"{s['n']} 波の中"
res = lambda e: '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
strip = lambda s: re.sub(r'（[^）]*）', '', s).strip()
P = []
for lo, hi, k in ((7, 7, 6), (8, 8, 5), (9, 99, 5)):
    s = sorted([x for x in LB if x['lab']['H1']['own'] and lo <= x['lab']['H1']['own']['n'] <= hi and yr(x['te']) not in HO], key=lambda x: x['te'])
    ok = [x for x in s if x['mfe'] >= 2]; ng = [x for x in s if x['mfe'] < 2]; a = k // 2; b = k - a
    P += ok[::max(1, len(ok) // a)][:a] + ng[::max(1, len(ng) // b)][:b]
    print(lo, len(s), '2R', len(ok))
out = []
for i, x in enumerate(sorted(P, key=lambda x: x['te']), 1):
    e = E[(x['te'], x['v'])]; it = item3(i, e); side = '買い' if e['v'] > 0 else '売り'; L_ = x['lab']
    it['pts'] = [dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip(e['trig'])}）→ {res(e)}", s='g')]),
                 dict(k='1時間の波', c=[dict(t=f"入る向き {nn(L_['H1']['own'])}・反対の目線 {nn(L_['H1']['opp'])}", s='w')]),
                 dict(k='4H・日足', c=[dict(t=f"4H 入る向き {nn(L_['H4']['own'])}・反対 {nn(L_['H4']['opp'])}／日足 入る向き {nn(L_['D1']['own'])}・反対 {nn(L_['D1']['opp'])}", s='g')]),
                 dict(k='根拠', c=[dict(t=e['line'], s='g')])]
    te = e['te']; now = te if pagetime.usdst(te) else te - 60; S_ = vnow.snapshot(now)   # wave numbers of both views, as known at the entry (as mktx.py)
    for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        for vv in (e['v'], -e['v']):
            mv = [m for m in S_[wtf] if m['vw'] == vv]
            k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
            for m in mv[k0:]:
                n = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(n) % 2 else -vv)
                lab = '起点' if m['txt'] == '起点' else n + ('?' if 'なら' in m['txt'] else '')
                it['marks'].append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt=lab, vw=vv, tf=wtf, w=1, hl=hl))
    it['id'] = f"EURUSD-WH7-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['q'] = it['text'] = it['kind'] = '1時間 7 波の中から先の入り'
    out.append(it)
json.dump(out, open(f'{ER}/results/chk_w7_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
