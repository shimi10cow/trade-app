# 12/30 あなた「外れた所を見る」→ 格上げ（tlup）と答えが合わない入りのチャート。組 M・N の同じ件に、触れた H1 の TL（2 点）と、H4 の点 2 つで引ける線（tlup の (a)(b)）を足す。
import json, sys, pandas as pd, collections
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/wavecls'); from tlup import *
ER = '/home/user/trade-app/research/studies/entry_review'
A = json.load(open(f'{R}/all.json')); U = json.load(open(f'{R}/tlup.json')); IT = {x['id']: x for x in json.load(open(f'{ER}/results/chk_tl2_20261229.json'))}
AN = {}
for l in open(f'{ER}/db/whynot_20261230a.jsonl'):
    x = json.loads(l); n = x['data'].get('note', '')
    if x['id'] in IT and n.startswith('【'): AN[x['id']] = (n[1:n.index('】')], n)
ent = {}
for e in A:
    if e['dup'] != 1: continue
    for g in 'MN':
        i = f"EURUSD-H43{g}-" + pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M')
        if i in IT and e['hk'] == [r for r in IT[i]['pts'] if r['k'] == '根拠'][0]['c'][0]['t'].replace('・', '・') or i in IT and i not in ent: ent.setdefault(i, e)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
out = []; C = collections.Counter()
for i, (a, note) in sorted(AN.items()):
    e = ent.get(i); k = f"{e['t0']},{e['te']},{e['v']}"; up = U.get(k, e['hk']) != e['hk']; good = a in ('いる', '完璧')
    if not ((good and not up) or (a == 'いらない' and up)): continue
    grp = '外れ1 いる・完璧なのに格上げされない' if good else '外れ2 いらないのに格上げされた'; C[grp] += 1
    it = json.loads(json.dumps(IT[i])); it['id'] = i.replace('-H43', '-H43X'); it['kind'] = it['q'] = it['text'] = grp
    tend = it['t']; info = []
    for r in line_of(e, 'H1'):
        it['lns'].append(dict(n=len(it['lns']) + 1, k='old', lab='触れた H1 の TL', tf='H1', ta=r[2], pa=r[3], tb=r[4], pb=r[5], t0=r[2], t1=int(tend), br=0))
        u = up_time(r, 'H1', 'H4', e['t0'], e['a4']); info.append(f"H1 の TL（{dts(r[2])} {r[3]:.5f} → {dts(r[4])} {r[5]:.5f}）：2 点とも H4 の点で高値更新済み＝{'はい' if u else 'いいえ'}")
    for p, q, tu in big_line(e, 'H4'):
        it['lns'].append(dict(n=len(it['lns']) + 1, k='old', lab='H4 の点 2 つの線', tf='H4', ta=p[2], pa=p[3], tb=q[2], pb=q[3], t0=p[2], t1=int(tend), br=0))
        info.append(f"H4 の点 2 つの線（{dts(p[2])} {p[3]:.5f} → {dts(q[2])} {q[3]:.5f}、更新 {dts(tu)}）が触れた所にある")
    if not info or not any('H4 の点 2 つの線' in s for s in info): info.append('触れた所に H4 の点 2 つで引ける線は見つからない')
    it['pts'] = [dict(k='組', c=[dict(t=grp, s='w')]), dict(k='あなたの答え', c=[dict(t=note, s='w')]), dict(k='格上げの判定', c=[dict(t=s, s='g') for s in info])] + [r for r in it['pts'] if r['k'] != '組']
    out.append(it)
json.dump(out, open(f'{ER}/results/chk_upx_20261230.json', 'w'), ensure_ascii=False); print(dict(C), [x['id'] for x in out])
for x in out: print(x['id'], [c['t'] for c in x['pts'][2]['c']])
