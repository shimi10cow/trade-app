# 12/30 案 D（あなた「20 件チャートを出す」）：h1pbx2 の「数える」のうち、次の押し（なければ入りの押し）が切り上がっていない（売りなら切り下がっていない）ものは、2 つで 1 つの押し（合わせて1つ、回数 -1）。読むだけの付け直し → h1pbx3.json（d=1 が案 D で変わった所）
import json, os
ER = '/home/user/trade-app/research/studies/entry_review'; R = f'{ER}/results/' + os.environ.get('WNAME', 'full20')
PX = json.load(open(f'{R}/h1pbx.json')); PB = json.load(open(f'{R}/h1pbx2.json')); A = {f"{e['t0']},{e['te']},{e['v']}": e for e in json.load(open(f'{R}/all.json')) if e['dup'] == 1}
out = {}
for k, q in PB.items():
    q = dict(q); e = A.get(k)
    if e and q['cls'] == '数える':
        c = PX[k].get('c1') or PX[k].get('c2'); nx = ((e['ma'].get('pbx') or [{}])[0].get('p') or e['ma']['cur']['p'])
        if e['v'] * (nx - c['lo'][1]) <= 0: q.update(cls='合わせて1つ', pba2=q['pba2'] - 1, d=1)
    out[k] = q
json.dump(out, open(f'{R}/h1pbx3.json', 'w'), ensure_ascii=False); print(sum(1 for q in out.values() if q.get('d')))
