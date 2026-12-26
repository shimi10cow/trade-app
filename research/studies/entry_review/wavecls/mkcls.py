# 12/26 (user: 4H 3波の中をチャートで見る): 12 standard-rule candidates from 「4H 3波の中」, spread over the H1 wave at entry
# (1・2 / 3・4 / 5+ : 4 / 5 / 3). Item = the full-condition item (mkfull item3) + the wave counts at entry (4H and 1時間, as known then).
import os, json, random, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split():
    k, v = kv.split('='); os.environ[k] = v
src = open('mkfull.py').read().split("K=json.load(open('std.json'))")[0]
exec(src)
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves')
import vnow, pagetime, pandas as pd
L = json.load(open('/home/user/trade-app/research/studies/entry_review/results/cls_labels.json'))
C = {(e['te'], e['v']): e for e in json.load(open('/home/user/trade-app/research/studies/entry_review/results/cls_cands.json'))}
h = lambda e, tf: (e['lab'][tf]['own'] or {}).get('n')
O = [e for e in L if h(e, 'H4') == 3 and h(e, 'H1')]
random.seed(1226)
pick = []
for a, b, k in ((1, 2, 4), (3, 4, 5), (5, 99, 3)):
    X = [e for e in O if a <= h(e, 'H1') <= b]; pick += random.sample(X, k)
pick.sort(key=lambda e: e['te'])
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
VW = {1: '買い', -1: '売り'}
def st(M, v):
    run = [m for m in M if m['vw'] == v and '途中' in m['txt']]; nar = [m for m in M if m['vw'] == v and 'なら' in m['txt']]
    if not run: return 'なし'
    n = int(''.join(c for c in run[-1]['txt'] if c.isdigit()))
    return f'{n+1}波の中（押し）' if nar and nar[-1]['t'] >= run[-1]['t'] else f'{n}波の中'
look = []
for i, w in enumerate(pick, 1):
    e = C[(w['te'], w['v'])]; v = e['v']
    x = item3(i, e)
    now = e['te'] if pagetime.usdst(e['te']) else e['te'] - 60
    S_ = vnow.snapshot(now)
    for tf, pre, days in (('H4', '4H', 40), ('H1', '1h', 6)):
        mv = [m for m in S_[tf] if m['vw'] == v]
        k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= e['te'] - days * 1440] or
                 [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
        for m in mv[k0:]:
            x['marks'].append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt=f"{pre} {m['txt']}", vw=v))
    ctx = f"週足 {st(S_['W1'], v)}・日足 {st(S_['D1'], v)}・4H {st(S_['H4'], v)}・1時間 {st(S_['H1'], v)}（{VW[v]}目線、入った時点で分かる数え）"
    q = (f"【4H 3波の中 {i}】自動はここで{'買う' if v > 0 else '売る'}。4H は 3 波がもう伸びている途中で、1時間は {st(S_['H1'], v)}。"
         f"見てほしい所：入ってよい所か／もう走った後（追撃）か／レンジの中か／今の条件（推進TL など）で省けているはずの所か。")
    x['pts'][0] = dict(k='質問', c=[dict(t=q, s='w')]); x['pts'].insert(1, dict(k='波の位置', c=[dict(t=ctx, s='g')]))
    x['q'] = x['text'] = q
    x['id'] = x['id'].split('-')[0] + f"-WQ1-{d(e['te']).replace(' ', '-').replace(':', '')}"
    for m in x['marks']: m.setdefault('vw', v)   # 12/26: 「ここで入る」「反発」 in the trade's colour
    x['kind'] = '4H 3波の中'; x['ln']['span'] = 10
    for r in x['pts']:
        if r['k'] == '2 H4 の位置': r['k'] = '2 H4 の位置（前の数え方）'
    look.append(x); print(i, d(e['te']), VW[v], 'H1', h(w, 'H1'), 'W1', st(S_['W1'], v), 'mfe', round(e['mfe'], 1), x['id'])
D = json.load(open('review/data/check_EURUSD.json')); D['look'] = look; D['at'] = '2026-12-26'
json.dump(D, open('review/data/check_EURUSD.json', 'w'), ensure_ascii=False)
json.dump(look, open('/home/user/trade-app/research/studies/entry_review/results/chk_wq1.json', 'w'), ensure_ascii=False)
