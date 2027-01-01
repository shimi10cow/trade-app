# 1/1 pbline.py の線（入りごとに 1 本）を、2 期間の全部の入りに引いてページ用に選ぶ → results/sel_pb2_20270101.json（ページは SP/mkpb.py）
import json, pandas as pd, pbline as PL
ER = '/home/user/trade-app/research/studies/entry_review'
D = {'AUDJPY': ('aj21', '2023-10-08', '2024-01-01'), 'EURUSD': ('eu21c', '2005-02-08', '2005-06-01')}
mn = lambda s: pd.Timestamp(s).value // 60_000_000_000; d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
WANT = {}
for S, te, v, a, b in [k for k in __import__('pbline').__dict__.get('K', [])]: pass
src = open(PL.__file__).read(); K = eval(src[src.index('K = [') + 4:src.index(']\n', src.index('K = [')) + 1])
for S, te, v, a, b in K: WANT[(S, mn(te), v)] = (a, b)
W2 = [('2005-02-18 20:00',-1,'02-17 00:00','02-17 23:00'),('2005-02-26 02:30',1,'02-24 21:00','02-25 18:00'),('2005-03-01 06:30',-1,'02-25 21:00','03-01 00:00'),('2005-03-02 10:00',-1,'02-21 22:00','03-01 12:00'),('2005-03-03 00:30',1,'03-01 21:00','03-02 16:00'),('2005-03-04 19:00',1,'03-01 21:00','03-03 19:00'),('2005-03-04 23:00',1,'03-01 21:00','03-03 19:00'),('2005-03-11 22:45',1,'03-10 16:00','03-11 08:00'),('2005-03-30 21:45',1,'03-23 10:00','03-28 20:00'),('2005-04-06 18:15',1,'04-04 15:00','04-05 08:00'),('2005-04-08 02:15',-1,'04-06 23:00','04-07 20:00'),('2005-04-26 05:15',1,'04-22 21:00','04-25 15:00'),('2005-05-04 05:00',1,'04-29 15:00','05-03 05:00'),('2005-05-04 10:45',1,'04-29 14:00','05-03 05:00'),('2005-05-11 21:45',-1,'05-10 16:00','05-11 13:00'),('2005-05-24 10:45',-1,'05-23 16:00','05-24 01:00'),('2005-02-28 17:00',-1,None,None),('2005-03-28 21:30',-1,None,None),('2005-05-09 11:15',-1,None,None),('2005-05-05 16:15',1,'05-04 13:00','05-05 01:00')]   # 1/1 EURUSD answers (20270101q)
WANT = {k: v for k, v in WANT.items() if k[0] != 'EURUSD'}
for te, v, a_, b_ in W2: WANT[('EURUSD', mn(te), v)] = (a_, b_)
out = {}; cnt = {}
for S, (dd, a, b) in D.items():
    A = [e for e in json.load(open(f'{ER}/results/{dd}/all.json')) if e['dup'] == 1 and mn(a) <= e['t0'] < mn(b)]
    H = json.load(open(f'{ER}/results/{dd}/htf_D1_H4_all.json')); R = json.load(open(f'{ER}/results/{dd}/a2_all.json')); DD = PL.load(S, a, b)
    out[S] = {}
    for e in A:
        k = f"{e['te']},{e['v']}"
        if k not in H: continue
        r = PL.line2(DD, e['te'], e['v']); w = WANT.get((S, e['te'], e['v']))
        f = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%m-%d %H:%M')
        if w: g = 'あなたの線と同じ' if ((f(r[0]), f(r[2])) if r else (None, None)) == w else 'あなたの線と違う'
        else: g = '線が引けない' if not r else ('線が入りの前に割れた' if r[5] and r[5] <= e['te'] else '線が入りの時まだ割れていない')
        cnt[g] = cnt.get(g, 0) + 1
        ln = [[r[0], r[1], r[2], r[3], 0, r[5], '調整TL']] if r else []
        tx = '線は最後に調整 TL になる 1 本だけ（入りの前の最後の 2 つの H1 のダウの点を結ぶ。引けなければ 1 点目を 1 つ前へ。押しの中にダウの点が 2 つない所は引かない。実体は 0.5 ATR まで抜けてよい）' + (('。あなたの線：' + (f'{w[0]}→{w[1]}' if w[0] else 'H1 では引かない')) if w else '')
        h = H[k]['new']; out[S][k] = [g, (h.get('D1') or {}).get('n'), (h.get('H1') or {}).get('n'), R.get(k, [0])[0], (h.get('H4') or {}).get('n'), 'N', 'H1', ln, tx]
json.dump(out, open(f'{ER}/results/sel_pb2_20270101.json', 'w'), ensure_ascii=False); print(cnt, {S: len(v) for S, v in out.items()})
