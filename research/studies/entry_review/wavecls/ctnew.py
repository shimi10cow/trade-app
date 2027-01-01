# 1/1 あなた「今回の引き方で変わった所、こういう調整 TL を引くようになる、という所だけ何個か出して」。
# A2 の線（NEWEST=M15,H1・推進 TL の待ちなし・割れた後は押しが更新するまで同じ 1 点目から引き直さない）を 1 期間だけ作った（q1_<SYM>）。
# エントリー前の調整 TL（入りと逆に傾く、1 点目が触れた時から H1 2 日以内、入りの時に出ている線）が今と変わった入りを選ぶ → results/sel_ctnew_20270101.json
import json, collections
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad/review/data'
Q = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/q1_'
D = {'AUDJPY': ('aj21', '2023-10-08', '2024-01-01'), 'EURUSD': ('eu21c', '2005-02-08', '2005-06-01')}
import pandas as pd
mn = lambda s: pd.Timestamp(s).value // 60_000_000_000
out = {}
for S, (d, a, b) in D.items():
    A = json.load(open(f'{ER}/results/{d}/all.json')); H = json.load(open(f'{ER}/results/{d}/htf_D1_H4_all.json')); R = json.load(open(f'{ER}/results/{d}/a2_all.json'))
    OLD = [r for k in ('ptl', 'ctl') for r in json.load(open(f'{SP}/{k}_{S}.json'))['H1']]
    NEW = [r for k in ('ptl', 'ctl') for r in json.load(open(f'{Q}{S}/ld_{k}.json'))['H1']]
    pick = lambda L, e: sorted({tuple(r[2:6]) + (r[7],) for r in L if e['v'] * (r[5] - r[3]) < 0 and r[2] >= e['t0'] - 2 * 1440 and r[0] <= e['te'] < r[1]})
    C = []
    for e in A:
        k = f"{e['te']},{e['v']}"
        if e['dup'] != 1 or not (mn(a) <= e['t0'] < mn(b)) or k not in H: continue
        o, n = pick(OLD, e), pick(NEW, e)
        if o != n: C.append((e, o, n))
    print(S, '入り', sum(1 for e in A if e['dup'] == 1 and mn(a) <= e['t0'] < mn(b)), '変わった', len(C))
    C.sort(key=lambda x: x[0]['te']); C = C if len(C) <= 5 else [C[round(i * (len(C) - 1) / 4)] for i in range(5)]
    out[S] = {}
    for e, o, n in C:
        k = f"{e['te']},{e['v']}"; h = H[k]['new']
        ln = [[r[0], r[1], r[2], r[3], 0, r[4], '今の線'] for r in o if r not in n] + [[r[0], r[1], r[2], r[3], 0, r[4], '新しい線'] for r in n if r not in o] + [[r[0], r[1], r[2], r[3], 0, r[4], '同じ線'] for r in n if r in o]
        out[S][k] = ['H1 エントリー前の調整TL・引き方で変わった', (h.get('D1') or {}).get('n'), (h.get('H1') or {}).get('n'), R.get(k, [0])[0], (h.get('H4') or {}).get('n'), 'N', 'H1', ln]
json.dump(out, open(f'{ER}/results/sel_ctnew_20270101.json', 'w'), ensure_ascii=False)
print({S: len(v) for S, v in out.items()})
