# 1/1 pbline.py の線（入りごとに 1 本）を、2 期間の全部の入りに引いてページ用に選ぶ → results/sel_pb_20270101.json（ページは SP/mkpb.py）
import json, pandas as pd, pbline as PL
ER = '/home/user/trade-app/research/studies/entry_review'
D = {'AUDJPY': ('aj21', '2023-10-08', '2024-01-01'), 'EURUSD': ('eu21c', '2005-02-08', '2005-06-01')}
mn = lambda s: pd.Timestamp(s).value // 60_000_000_000; d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
WANT = {}
for S, te, v, a, b in [k for k in __import__('pbline').__dict__.get('K', [])]: pass
src = open(PL.__file__).read(); K = eval(src[src.index('K = [') + 4:src.index(']\n', src.index('K = [')) + 1])
for S, te, v, a, b in K: WANT[(S, mn(te), v)] = (a, b)
out = {}; cnt = {}
for S, (dd, a, b) in D.items():
    A = [e for e in json.load(open(f'{ER}/results/{dd}/all.json')) if e['dup'] == 1 and mn(a) <= e['t0'] < mn(b)]
    H = json.load(open(f'{ER}/results/{dd}/htf_D1_H4_all.json')); R = json.load(open(f'{ER}/results/{dd}/a2_all.json')); DD = PL.load(S, a, b)
    out[S] = {}
    for e in A:
        k = f"{e['te']},{e['v']}"
        if k not in H: continue
        r = PL.line(DD, e['te'], e['v']); w = WANT.get((S, e['te'], e['v']))
        f = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%m-%d %H:%M')
        if w: g = 'あなたの線と同じ' if r and (f(r[0]), f(r[2])) == w else 'あなたの線と違う'
        else: g = '線が引けない' if not r else ('線が入りの前に割れた' if r[5] and r[5] <= e['te'] else '線が入りの時まだ割れていない')
        cnt[g] = cnt.get(g, 0) + 1
        ln = [[r[0], r[1], r[2], r[3], 0, r[5], '調整TL']] if r else []
        tx = '線は最後に調整 TL になる 1 本だけ（1 点目＝押しの始まりの次の H1 のダウの点、引けなければ押しの始まり。2 点目は新しい点へ引き直す。割れた後は押しが高値を越えるまで引き直さない。実体は 0.5 ATR まで抜けてよい）' + (f'。あなたの線：{w[0]}→{w[1]}' if w else '')
        h = H[k]['new']; out[S][k] = [g, (h.get('D1') or {}).get('n'), (h.get('H1') or {}).get('n'), R.get(k, [0])[0], (h.get('H4') or {}).get('n'), 'N', 'H1', ln, tx]
json.dump(out, open(f'{ER}/results/sel_pb_20270101.json', 'w'), ensure_ascii=False); print(cnt, {S: len(v) for S, v in out.items()})
