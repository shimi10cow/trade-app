# 12/26 (user: 1時間 1・2波の中で根拠ごとの確認): 14 trades from the wide population (place + M15 trigger only) that entered in H1 wave 1 or 2,
# spread over the 根拠 (砦 3, 前の高値 2, 出入口 2, 2回止まった 2, 4H 推進TL 2, 日足推進TL 1, 1時間推進TL 2). Item = lines + entry + wave counts at entry
# + which standard filters would drop it.
import os, json, random, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2')      # the wide population's places
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves')
import vnow, pagetime, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
L = json.load(open(f'{ER}/results/wide/labels.json')); C = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide/wide.json'))}
seen = [x['t'] for x in json.load(open(f'{ER}/results/chk_wq1.json'))]
h = lambda e, tf: (e['lab'][tf]['own'] or {}).get('n')
P = [e for e in L if h(e, 'H1') in (1, 2) and all(abs(e['te'] - t) > 3 * 1440 for t in seen)]
random.seed(12262); pick = []; used = set()
for k, n in (('砦', 3), ('前の高値', 2), ('出入口', 2), ('2回止まった', 2), ('推進TL H4', 2), ('推進TL D1', 1), ('推進TL H1', 2)):
    X = [e for e in P if k in e['line'].split('・') and e['te'] not in used and all(abs(e['te'] - p['te']) > 3 * 1440 for p in pick)]
    for e in random.sample(X, n): pick.append(dict(e, kind=k)); used.add(e['te'])
pick.sort(key=lambda e: e['te'])
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
VW = {1: '買い', -1: '売り'}
NM = dict(BR='伸び切りは調整TL 待ち', H1S='1時間推進TL は 4H の初めだけ', FX3='初め以外は水平線が必要', RUNW='起点から 9 ATR 以上', RUNMAX='押しの底から 3.5 ATR 以上',
          IMPX='強い押しのダブルボトム', CTR='逆の H4 が 5 ATR 以上進んだ', OPP='すぐ先に逆の推進TL', LH='ネックは切り下げた高値だけ')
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
    for m in x['marks']: m.setdefault('vw', v)
    ctx = f"週足 {st(S_['W1'], v)}・日足 {st(S_['D1'], v)}・4H {st(S_['H4'], v)}・1時間 {st(S_['H1'], v)}（{VW[v]}目線、入った時点で分かる数え）"
    dr = '・'.join(NM[f] for f in w['drop'] if f in NM) or 'どれにも当たらない（標準でも入る）'
    q = (f"【根拠 {i}：{w['kind']}】自動はここで{'買う' if v > 0 else '売る'}。1時間は {st(S_['H1'], v)}（切り替わりの所）。"
         f"見てほしい所：この根拠で入ってよいか／根拠が弱い・違うか。")
    rows = [dict(k='質問', c=[dict(t=q, s='w')]), dict(k='波の位置', c=[dict(t=ctx, s='g')])]
    rows += [r for r in x['pts'] if r['k'] in ('3 エリア', '4 調整の終わり', '5 きっかけ')]
    rows.append(dict(k='標準の絞り', c=[dict(t=f'この絞りなら落ちる：{dr}', s='g')]))
    x['pts'] = rows; x['q'] = x['text'] = q
    x['id'] = f"EURUSD-WR1-{d(e['te']).replace(' ', '-').replace(':', '')}"; x['kind'] = f"根拠 {w['kind']}"; x['ln']['span'] = 10
    look.append(x); print(i, d(e['te']), VW[v], w['kind'], '|', e['line'], '| H1', h(w, 'H1'), '| drop', w['drop'], 'mfe', round(e['mfe'], 1))
D = json.load(open('review/data/check_EURUSD.json')); D['look'] = look; D['at'] = '2026-12-26'
json.dump(D, open('review/data/check_EURUSD.json', 'w'), ensure_ascii=False)
json.dump(look, open(f'{ER}/results/chk_wr1.json', 'w'), ensure_ascii=False)
