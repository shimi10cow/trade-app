# 12/30 あなた「その決め方で付け直す」「でも合わせすぎな気がする。もうちょっとアバウトに」「もう一回チャート出して」
#  → 丸い数字にした決め方（読むだけ、記録の付け直し）：クロス付近の数えていない押し（h1pbx の ① ②）は
#   (1) その前の上げ（前の安値 → その前の高値）が 2 ATR4 以上なら押しとして数える。
#   (2) ただし次の押し（数えた押し 1、なければ入りの押し）と値段の差が 0.5 ATR4 以内で、間の伸び（間の高値がその前の高値を越えた幅）が 0.5 ATR4 以下なら、2 つで 1 つ。
#  pba2 ＝ 付け直した押しの回数、cls ＝ 数える／合わせて1つ／上げが小さい
import json, os
os.environ.setdefault('WNAME', 'full20')
exec(open('/home/user/trade-app/research/studies/entry_review/wavecls/h1ma.py').read().split('out = {}')[0])
R = f'{ER}/results/' + os.environ.get('WNAME', 'full20'); PX = json.load(open(f'{R}/h1pbx.json')); A = json.load(open(f'{R}/all.json')); K = None if os.environ.get('PBXALL') else {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}   # 12/30 PBXALL=1: every entry (first on its bar), not only keep2a
PUSH, NEAR, OVER = 2.0, 0.5, 0.5
out = {}
for e in A:
    k = f"{e['t0']},{e['te']},{e['v']}"
    if (K is not None and (e['t0'], e['te'], e['v']) not in K) or e['dup'] != 1 or k not in PX: continue
    px = PX[k]; v, a4 = e['v'], e['a4']; pba = e['ma'].get('pba') or 0; c = px.get('c1') or px.get('c2')
    if not c: out[k] = dict(pba2=pba, cls='なし'); continue
    P = {}
    for q in P1[:PT.searchsorted(e['te'], 'right')]: P[q[0]] = q
    prev = [q for q in sorted(P.values(), key=lambda q: q[2]) if q[1] == -v and q[2] < c['hi'][0]]
    push = v * (c['hi'][1] - prev[-1][3]) / a4 if prev else 0
    nxt = (e['ma'].get('pbx') or [None])[0]; nt, np_ = (nxt['t'], nxt['p']) if nxt else (e['ma']['cur']['i'], e['ma']['cur']['p'])
    i0, i1 = HJ.searchsorted(c['lo'][0], 'right'), HJ.searchsorted(nt, 'right'); mid = (Hh[i0:i1].max() if v > 0 else Hl[i0:i1].min()) if i1 > i0 else c['hi'][1]
    over = v * (mid - c['hi'][1]) / a4; near = abs(np_ - c['lo'][1]) / a4
    if push < PUSH: cls, n = '上げが小さい', pba
    elif near <= NEAR and over <= OVER: cls, n = '合わせて1つ', pba
    else: cls, n = '数える', pba + 1
    out[k] = dict(pba2=n, cls=cls, push=round(push, 2), near=round(near, 2), over=round(over, 2), hi_from_cross_h=round((c['hi'][0] - (px['cx'] - 60)) / 60, 1))
json.dump(out, open(f'{R}/h1pbx2.json', 'w'), ensure_ascii=False)
import collections; print(collections.Counter(x['cls'] for x in out.values()))
# 20 件の答えと
AN = {}
for l in open(f'{ER}/db/whynot_20261230b.jsonl'):
    x = json.loads(l)
    if '-H43P' in x['id']: AN[x['id']] = x['data'].get('note', '')
import pandas as pd
ok = 0
for e in A:
    k = f"{e['t0']},{e['te']},{e['v']}"
    for g in ('P1', 'P2'):
        i = f"EURUSD-H43{g}-" + pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M')
        if e['dup'] == 1 and i in AN and k in out:
            n = AN[i]; want = '数える' if '数えていない押しも数える' in n else '合わせて1つ' if ('一つ' in n or '1つ' in n or '一個目' in n) else '変わらない'
            got = out[k]['cls']; hit = (want == '数える') == (got == '数える'); ok += hit; print(i[10:], want, got, '○' if hit else '×')
print('合う', ok)
