# 12/26 WT1 items (user: 「推進トレンドラインが効いてると判断したやつが、ちゃんといいラインになってるか全部チェックする。日足・4時間・1時間全部。怪しいやつ全部出して」).
# From results/tl_quality.json (wide_nt): every distinct 推進TL that a trade used as its ground although, on its own TF before the touch,
# a close went beyond it (xc >= 1) or a whole candle went beyond it (xd >= 1). One item per line, at the first trade that used it.
# Wicks alone are fine (user). Lines starting in a hold-out year are left out. Marks = the bars that closed beyond. Answers QA.tl. Run from the scratchpad.
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
C = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_nt/wide.json'))}
X = json.load(open(f'{ER}/results/tl_quality.json'))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
HO = (2008, 2015, 2020)
_m = bars('1h', 60); TB = {'H1': (_m[0], _m[3]), 'H4': (HJ, Hc), 'D1': (DJ, Dc)}; BL = {'H1': 60, 'H4': 240, 'D1': 1440}
first = {}
for x in sorted(X, key=lambda x: x['te']):
    if not (x['xc'] >= 1 or x['xd'] >= 1) or yr(x['ta']) in HO: continue
    first.setdefault((x['tf'], x['ta'], x['pa'], x['tb'], x['pb']), x)
pick = sorted(first.values(), key=lambda x: ({'D1': 0, 'H4': 1, 'H1': 2}[x['tf']], x['te']))
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
TFN = {'D1': '日足', 'H4': '4H', 'H1': '1時間'}
look = []
for i, w in enumerate(pick, 1):
    e = C[(w['te'], w['v'])]; v = e['v']; x = item3(i, e); tf = w['tf']
    x['lns'] = [l for l in x['lns'] if abs(l['ta'] - w['ta']) < 5 and abs(l['pa'] - w['pa']) < 1e-6] or x['lns']
    for l in x['lns']: l['lab'] = f"{TFN[tf]} 推進TL（自動は効いていると見た）"
    J, Cc = TB[tf]
    x['marks'] = [m for m in x['marks'] if 'ここで入る' in m.get('txt', '')]
    for b in w['brk']:
        k = J.searchsorted(b, 'right') - 1; x['marks'].append(dict(t=int(b - BL[tf]), p=float(Cc[k]), txt='実体で越えた', vw=v))
    for m in x['marks']: m.setdefault('vw', v)
    sd = '買う' if v > 0 else '売る'
    q = f"【線 {i}：{TFN[tf]} 推進TL】自動はこの線を効いている（割れていない）と見て、ここで{sd}。印＝線を実体で越えた足。見てほしい所：この線は効いているか。"
    cnt = f"線の 1 点目から触れるまで（{TFN[tf]}）：実体で越えた回数 {w['xc']}・足ごと線から離れた本数 {w['xd']}・一番深く越えた終値 {w['dmax']} ATR・ヒゲだけの突き抜け {w['xw']} 本"
    rows = [dict(k='質問', c=[dict(t=q, s='w')]), dict(k='線の数え', c=[dict(t=cnt, s='g')])]
    rows += [r for r in x['pts'] if r['k'] in ('3 エリア', '5 きっかけ')]
    x['pts'] = rows; x['q'] = x['text'] = q
    x['id'] = f"EURUSD-WT1-{tf}-{d(e['te']).replace(' ', '-').replace(':', '')}"; x['kind'] = f"{TFN[tf]} 推進TL"
    x['ln']['tf'] = tf; x['ln']['span'] = max(3, (e['te'] - w['ta']) / 1440 + {'D1': 20, 'H4': 4, 'H1': 1}[tf])
    look.append(x)
print({tf: sum(w['tf'] == tf for w in pick) for tf in ('D1', 'H4', 'H1')}, len(look))
D = json.load(open('review/data/check_EURUSD.json')); D['look'] = look; D['at'] = '2026-12-26'
json.dump(D, open('review/data/check_EURUSD.json', 'w'), ensure_ascii=False)
json.dump(look, open(f'{ER}/results/chk_wt1.json', 'w'), ensure_ascii=False)
