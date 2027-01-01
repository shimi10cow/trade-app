# 1/1 あなた「調整 TL が引けたものと引けなかったものをそれぞれ出して。H1 も H4 も日足も大事。エントリー前の調整 TL（M15・H1：H4 の上げの中の H1 の下げのような、この押しの線）と、
#  転換確認の調整 TL（H4・日足：入りたいトレンドの 1 波の前の、逆のトレンドの線が割れて、長いトレンドが切り替わったと確かめる線）。40〜50 件」
# 選ぶだけ（入りも数えも変えない）。線は review/data の ptl_/ctl_<SYM>.json（ページの自動の線と同じ）。
#  エントリー前：入りと逆に傾く線（買いなら下がる線）で、1 点目が触れた時から H1 2 日・H4 5 日以内、入りの時に出ていて（from<=te）まだ残っている（to>te）。
#  転換確認：入りと逆に傾く線で、1 点目がその時間足の数えの起点（新しい数え）より前、割れたのが起点から入りまでの間。
# 元：H4 2・4・6 波の押しの入り（新しい数え、htf_D1_H4_all の new）、dup==1。→ results/sel_ct_20270101.json
import json, collections
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad/review/data'
D = {'EURUSD': 'eu21c', 'AUDUSD': 'au21c', 'GBPUSD': 'gu21', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'CADJPY': 'cj21', 'EURJPY': 'ej21', 'USDCHF': 'uf21'}
BACK = {'H1': 2 * 1440, 'H4': 5 * 1440}
GR = [('H1', '前'), ('H4', '前'), ('H4', '転'), ('D1', '転')]
NM = lambda tf, k, y: f"{'日足' if tf == 'D1' else tf} {'エントリー前' if k == '前' else '転換確認'}の調整TL・{'引けた' if y else '引けていない'}"
C = collections.defaultdict(list); N = collections.Counter()
for S, d in D.items():
    A = json.load(open(f'{ER}/results/{d}/all.json')); H = json.load(open(f'{ER}/results/{d}/htf_D1_H4_all.json')); R = json.load(open(f'{ER}/results/{d}/a2_all.json'))
    P = json.load(open(f'{SP}/ptl_{S}.json')); Q = json.load(open(f'{SP}/ctl_{S}.json'))
    for e in A:
        k = f"{e['te']},{e['v']}"
        if e['dup'] != 1 or k not in H or k not in R: continue
        h = H[k]['new']; h4 = h.get('H4') or {}
        if not (h4.get('ph') == '押し' and h4.get('n') in (2, 4, 6)): continue
        v, t0, te = e['v'], e['t0'], e['te']
        for tf, kd in GR:
            L = [r for r in P[tf] + Q[tf] if v * (r[5] - r[3]) < 0]
            if kd == '前': F = [r for r in L if r[2] >= t0 - BACK[tf] and r[0] <= te < r[1] and not (r[7] and r[7] <= t0 - BACK[tf])]
            else:
                o = (h.get(tf) or {}).get('org')
                if not o: continue
                F = [r for r in L if r[2] < o and r[7] and o <= r[7] <= te]
            y = bool(F); N[(tf, kd, y)] += 1
            C[NM(tf, kd, y)].append(dict(S=S, k=k, te=te, lines=[r[2:8] for r in F][:4], D1=(h.get('D1') or {}).get('n'), H1=(h.get('H1') or {}).get('n'), H4=h4['n'], a2=R[k][0], tf=tf))
print('件数（8 ペア、H4 2・4・6 波の押し）')
for tf, kd in GR: print(f"  {NM(tf, kd, True)} {N[(tf, kd, True)]}  / 引けていない {N[(tf, kd, False)]}")
# 6 件ずつ：ペアを回して、年に散らす
out = collections.defaultdict(dict); PS = list(D)
for gi, (g, L) in enumerate(C.items()):
    by = collections.defaultdict(list)
    for x in sorted(L, key=lambda x: x['te']): by[x['S']].append(x)
    got = []; j = gi
    while len(got) < 6 and any(by.values()):
        S = PS[j % len(PS)]; j += 1
        if not by[S]: continue
        Ls = by[S]; x = Ls.pop((len(Ls) * (len(got) * 37 + gi * 11 + 5) // 100) % len(Ls)); got.append(x)
    for x in got: out[x['S']][x['k']] = [g, x['D1'], x['H1'], x['a2'], x['H4'], 'C', x['tf'], x['lines']]
json.dump(out, open(f'{ER}/results/sel_ct_20270101.json', 'w'), ensure_ascii=False)
print('選んだ', {S: len(v) for S, v in out.items()}, sum(len(v) for v in out.values()))
