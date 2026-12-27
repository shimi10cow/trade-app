# 12/27 EURUSD-W3-* items from w3_pick.json (w3pick.py): the 3 波の中 groups. Wave numbers of 日足・4H・1時間, both views, as known at the entry.
#  Run from the scratchpad (mkfull.py).
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime
ER = '/home/user/trade-app/research/studies/entry_review'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
E = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_std/wide.json'))}
nn = lambda s: 'なし' if not s else f"{s['n']} 波の中"
strip_ = lambda s: re.sub(r'（[^）]*）', '', s).strip()
out = []
for i, pk in enumerate(json.load(open(f'{ER}/results/w3_pick.json')), 1):
    e = E[(pk['te'], pk['v'])]; it = item3(i, e); side = '買い' if e['v'] > 0 else '売り'; L_ = pk['lab']
    it['marks'] = [m for m in it['marks'] if 'ここで入る' in m.get('txt', '')]
    for wtf, ms in pk['M'].items():
        for m in ms:
            vv = m['vw']; nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
            it['marks'].append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf=wtf, w=1, hl=hl))
    res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
    it['pts'] = [dict(k='組', c=[dict(t=pk['g'], s='w')]),
                 dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip_(e['trig'])}）→ {res}", s='g')]),
                 dict(k='波', c=[dict(t=f"1時間 入る向き {nn(L_['H1']['own'])}・反対 {nn(L_['H1']['opp'])}／4H 入る向き {nn(L_['H4']['own'])}・反対 {nn(L_['H4']['opp'])}／日足 入る向き {nn(L_['D1']['own'])}・反対 {nn(L_['D1']['opp'])}", s='g')]),
                 dict(k='根拠', c=[dict(t=e['line'], s='g')])]
    it['ln']['tf'] = 'H1' if pk['g'].startswith('1時間') else 'H4'
    it['id'] = f"EURUSD-W3-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['q'] = it['text'] = it['kind'] = pk['g']
    out.append(it)
json.dump(out, open(f'{ER}/results/chk_w3_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
