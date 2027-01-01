# 1/1 あなた「差分が分かるように、その 4 つについてチャートを出して、切り替えできるボタンを作って」。
# 案1＝前の線・案2＝案を入れた線。線は 1 期間だけ作った（q2＝④、qA＝④+①、qB＝④+③）。→ results/sel_ab4_20270101.json（ページは SP/mkab4.py）
import json, pandas as pd, numpy as np
ER = '/home/user/trade-app/research/studies/entry_review'; SPD = '/tmp/claude-0/s/784052288241/scratchpad'
Q = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/'
D = {'AUDJPY': ('aj21', '2023-10-08', '2024-01-01'), 'EURUSD': ('eu21c', '2005-02-08', '2005-06-01')}
mn = lambda s: pd.Timestamp(s).value // 60_000_000_000
ld = lambda p: [r for k in ('ptl', 'ctl') for r in json.load(open(p.format(k)))['H1']]
G = ('案④ 外側の古い点から・待ちなし', '案① 割れた後は押しが更新するまで引かない', '案③ 実体が少し抜けても引く', '案② 今回の押しの中の線だけ')
TX = {G[0]: '案1＝今の線（推進 TL の待ちあり）・案2＝外側の古い点から、待ちなし。ボタンで切り替えて見てください',
      G[1]: '案1＝案④だけ・案2＝線が割れた後、押しが高値（安値）を更新するまで、割れた所より前の 1 点目からは引かない',
      G[2]: '案1＝案④だけ（実体は抜けない）・案2＝実体が ATR の 0.5 倍まで抜けても引く',
      G[3]: '案1＝入りの時に出ている線を全部・案2＝1 点目が今回の押しの始まり（売りなら戻りが始まった安値）より後の線だけ'}
def rows(L, e, lab, d0=8):
    return [[r[2], r[3], r[4], r[5], 0, r[7], lab] for r in L if e['v'] * (r[5] - r[3]) < 0 and e['te'] - d0 * 1440 <= r[2] and r[0] <= e['te'] and ((r[7] and r[7] >= e['t0'] - 2 * 1440) or (not r[7] and e['te'] < r[1]))]   # 1/1 fix (user: 案2 に線がない): also the lines that broke between the touch (H1 2 days before) and the entry
out = {}
for S, (d, a, b) in D.items():
    A = [e for e in json.load(open(f'{ER}/results/{d}/all.json')) if e['dup'] == 1 and mn(a) <= e['t0'] < mn(b)]
    H = json.load(open(f'{ER}/results/{d}/htf_D1_H4_all.json')); R = json.load(open(f'{ER}/results/{d}/a2_all.json'))
    NOW = ld(SPD + '/review/data/{}_' + S + '.json'); Q2 = ld(Q + 'q2_' + S + '/ld_{}.json'); QA = ld(Q + 'qA_' + S + '/ld_{}.json'); QB = ld(Q + 'qB_' + S + '/ld_{}.json')
    m = pd.read_pickle(f'{SPD}/{S}_long_server.pkl')[a:b]; T = m.index.values.astype('int64') // 60_000_000_000
    def pbs(e):   # the pullback's start: the most extreme bar in the entry direction in the 5 days before the entry
        i0, i1 = T.searchsorted(e['te'] - 5 * 1440), T.searchsorted(e['te'])
        x = m.l.values[i0:i1] if e['v'] < 0 else -m.h.values[i0:i1]
        return int(T[i0 + int(np.argmin(x))]) if i1 > i0 else 0
    pk = []
    for e in A:
        k = f"{e['te']},{e['v']}"
        if k not in H: continue
        a0, a2 = rows(NOW, e, '案1'), rows(Q2, e, '案2')
        s4 = sorted(map(tuple, a0)) != sorted(map(tuple, [r[:6] + ['案1'] for r in a2]))
        b1, b2 = rows(Q2, e, '案1'), rows(QA, e, '案2'); s1 = sorted(r[:6] for r in b1) != sorted(r[:6] for r in b2)
        c1, c2 = rows(Q2, e, '案1'), rows(QB, e, '案2'); s3 = sorted(r[:6] for r in c1) != sorted(r[:6] for r in c2)
        t = pbs(e); d1 = rows(QA, e, '案1'); d2 = [r[:6] + ['案2'] for r in d1 if r[0] >= t]; s2 = len(d2) < len(d1)
        pk += [(G[0], e, a0 + a2)] * s4 + [(G[1], e, b1 + b2)] * s1 + [(G[2], e, c1 + c2)] * s3 + [(G[3], e, d1 + d2)] * s2
    out[S] = {}
    for g in (G[1], G[2], G[3], G[0]):   # the rare ones first (one entry shows one group)
        C = [x for x in pk if x[0] == g]; print(S, g, len(C), [pd.Timestamp(x[1]['te'] * 60, unit='s').strftime('%m-%d %H:%M') for x in C])
        C = C if len(C) <= 3 else [C[round(i * (len(C) - 1) / 2)] for i in range(3)]
        for _, e, ln in C:
            k = f"{e['te']},{e['v']}"
            if k in out[S]: continue
            h = H[k]['new']; out[S][k] = [g, (h.get('D1') or {}).get('n'), (h.get('H1') or {}).get('n'), R.get(k, [0])[0], (h.get('H4') or {}).get('n'), 'N', 'H1', ln, TX[g]]
json.dump(out, open(f'{ER}/results/sel_ab4_20270101.json', 'w'), ensure_ascii=False)
print({S: len(v) for S, v in out.items()})
