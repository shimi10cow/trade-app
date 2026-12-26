# 12/26 WN1 items (user: 「足 1 本の山のネックで入ってるのは、似た形を何個か目視したい」「ダブルボトムも合わせて確認」).
# From wide_nt, H1 inside wave 1 or 2: 8 entries whose M15 neck is a one-bar peak (rise 1 bar, drop 1 bar), 10 double bottoms whose neck is not.
# Marks: 谷1・谷2 (double bottom), the one-bar peak. Answers QA.wn. Run from the scratchpad.
import os, json, random, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves')
import vnow, pagetime, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
C = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_nt/wide.json'))}
N = json.load(open(f'{ER}/results/neck_shape.json'))
seen = [x['t'] for f in ('chk_wq1', 'chk_wr1') for x in json.load(open(f'{ER}/results/{f}.json'))]
ok = lambda x: x['h1'] in (1, 2) and all(abs(x['te'] - t) > 3 * 1440 for t in seen)
sp = lambda x: x['rise'] <= 1 and x['drop'] <= 1
random.seed(12263)
A = random.sample([x for x in N if ok(x) and sp(x)], 8)
B = [x for x in N if ok(x) and not sp(x) and 'ダブル' in x['trig'] and all(abs(x['te'] - a['te']) > 3 * 1440 for a in A)]
B = random.sample(B, 10)
pick = sorted([dict(x, grp='山') for x in A] + [dict(x, grp='DB') for x in B], key=lambda x: x['te'])
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
pg = lambda t: int(t if pagetime.usdst(t) else t + 60)
VW = {1: '買い', -1: '売り'}
def st(M, v):
    run = [m for m in M if m['vw'] == v and '途中' in m['txt']]; nar = [m for m in M if m['vw'] == v and 'なら' in m['txt']]
    if not run: return 'なし'
    n = int(''.join(c for c in run[-1]['txt'] if c.isdigit()))
    return f'{n+1}波の中（押し）' if nar and nar[-1]['t'] >= run[-1]['t'] else f'{n}波の中'
look = []
for i, w in enumerate(pick, 1):
    e = C[(w['te'], w['v'])]; v = e['v']; x = item3(i, e)
    now = e['te'] if pagetime.usdst(e['te']) else e['te'] - 60; S_ = vnow.snapshot(now)
    pk, tro = ('山', '谷') if v > 0 else ('谷', '山')
    x['marks'] = [m for m in x['marks'] if 'ここで入る' in m.get('txt', '')]
    if w['grp'] == 'DB' or 'ダブル' in w['trig']:
        if w['low1_t']: x['marks'].append(dict(t=int(w['low1_t'] - 15), p=w['low1_p'], txt=f'{tro}1', vw=v))
        x['marks'].append(dict(t=int(w['low2_t'] - 15), p=w['low2_p'], txt=f'{tro}2', vw=v))
    if w['grp'] == '山': x['marks'].append(dict(t=int(w['neck_t'] - 15), p=w['neck_p'], txt=f'足1本の{pk}', vw=v))
    for m in x['marks']: m.setdefault('vw', v)
    sd = '買う' if v > 0 else '売る'
    if w['grp'] == '山':
        q = f"【ネック {i}】自動は M15 の足 1 本の{pk}をネックにして{sd}（{'ダブルボトム' if v > 0 else 'ダブルトップ'}扱い）。" if 'ダブル' in w['trig'] else f"【ネック {i}】自動は M15 の足 1 本の{pk}をネックにして{sd}（ダウ転換）。"
        q += '見てほしい所：このネックで入ってよいか。'
    else:
        q = f"【ダブル{'ボトム' if v > 0 else 'トップ'} {i}】自動は{tro}1・{tro}2 の形と見て{sd}。見てほしい所：きれいな 2 つの{tro}か／押しは十分か。"
    ctx = f"日足 {st(S_['D1'], v)}・4H {st(S_['H4'], v)}・1時間 {st(S_['H1'], v)}（{VW[v]}目線）"
    rows = [dict(k='質問', c=[dict(t=q, s='w')]), dict(k='波の位置', c=[dict(t=ctx, s='g')])]
    rows += [r for r in x['pts'] if r['k'] in ('3 エリア', '5 きっかけ')]
    rows.append(dict(k='ネックの形', c=[dict(t=f"ネックまでの{'上げ' if v > 0 else '下げ'} {w['rise']} 本・ネックからの{'下げ' if v > 0 else '上げ'} {w['drop']} 本・ネックから{tro}2 まで {w['depth']} ATR", s='g')]))
    x['pts'] = rows; x['q'] = x['text'] = q
    x['id'] = f"EURUSD-WN1-{d(e['te']).replace(' ', '-').replace(':', '')}"; x['kind'] = 'ネック' if w['grp'] == '山' else 'ダブルボトム'; x['ln']['span'] = 2; x['ln']['tf'] = 'M15'
    look.append(x); print(i, d(e['te']), VW[v], w['grp'], e['trig'], '| rise', w['rise'], 'drop', w['drop'], 'depth', w['depth'], 'mfe', round(e['mfe'], 1))
D = json.load(open('review/data/check_EURUSD.json')); D['look'] = look; D['at'] = '2026-12-26'
json.dump(D, open('review/data/check_EURUSD.json', 'w'), ensure_ascii=False)
json.dump(look, open(f'{ER}/results/chk_wn1.json', 'w'), ensure_ascii=False)
