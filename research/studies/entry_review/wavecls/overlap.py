# 12/30 overlap: あなた「通貨を増やすデメリットは、エントリーが被る、DD とかリスクが同時に増えること。今の時点でその傾向があるか軽く測れる？」「先これ調べて」
#  → results/uj21/overlap.md（読むだけ、回し直しなし）。2 段目の後 keep2a、同じ入り（同じ足・同じ向き）は 1 つにまとめる。
#  決済：入った後の M15 で、損切り（sl）か 2R に先に触れた方（同じ足で両方なら損切り、今の測り方と同じ）。30 日で決まらなければその時の値段。
#  比べる年は 4 通貨とも揃っている年だけ（どこかで取っておいた年は除く）：2010 2012 2016 2018 2022 2024 2025 2026。
import json, sys, collections, itertools, numpy as np, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
sys.path.insert(0, SP); from rvlib import server_to_jst_min
PAIRS = [('EURUSD', 'full21'), ('AUDUSD', 'aud21'), ('EURJPY', 'ej21'), ('USDJPY', 'uj21')]
YRS = {2010, 2012, 2016, 2018, 2022, 2024, 2025, 2026}
T = []
for sym, W in PAIRS:
    A = json.load(open(f'{ER}/results/{W}/all.json')); K = {tuple(x) for x in json.load(open(f'{ER}/results/{W}/keep2a.json'))}
    E = {}
    for e in A:
        if (e['t0'], e['te'], e['v']) in K and e['yr'] in YRS: E.setdefault((e['te'], e['v']), e)
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); X = m.resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    J = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))) + 15; H, L, C = X.h.values, X.l.values, X.c.values
    for (te, v), e in sorted(E.items()):
        i = J.searchsorted(te, 'right'); end = J.searchsorted(te + 30 * 1440, 'right'); tp = e['px'] + v * 2 * e['R']; out = None
        for k in range(i, end):
            hs = (L[k] <= e['sl']) if v > 0 else (H[k] >= e['sl']); ht = (H[k] >= tp) if v > 0 else (L[k] <= tp)
            if hs: out = (int(J[k]), -1.0); break
            if ht: out = (int(J[k]), 2.0); break
        if out is None: k = min(end, len(J)) - 1; out = (int(J[k]), v * (C[k] - e['px']) / e['R'])
        T.append(dict(sym=sym, te=int(te), tx=out[0], v=v, r=out[1], yr=e['yr']))
T.sort(key=lambda x: x['te']); N = len(T)
cur = lambda s, v: {s[:3]: v, s[3:]: -v}   # 買い＝前の通貨を買って後ろの通貨を売る
o = ['# 通貨を増やした時の入りの重なりと DD（4 通貨、2 段目の後 keep2a）', '',
     f"比べた年：{' '.join(map(str, sorted(YRS)))}（4 通貨とも揃っている 8 年）。決済は 2R 利確か −1R 損切り（先に触れた方）。", '',
     '| 通貨 | 入り | 2R 届いた率 | 合計 R | 1 年あたり R |', '|---|---|---|---|---|']
for s, _ in PAIRS:
    g = [t for t in T if t['sym'] == s]; o.append(f"| {s} | {len(g)} | {round(100 * sum(t['r'] >= 2 for t in g) / len(g))}% | {sum(t['r'] for t in g):+.0f} | {sum(t['r'] for t in g) / len(YRS):+.1f} |")
o.append(f"| 4 通貨合わせて | {N} | {round(100 * sum(t['r'] >= 2 for t in T) / N)}% | {sum(t['r'] for t in T):+.0f} | {sum(t['r'] for t in T) / len(YRS):+.1f} |")
# ① 同時に持っている数
ev = sorted([(t['te'], 1) for t in T] + [(t['tx'], -1) for t in T], key=lambda x: (x[0], x[1])); n = 0; last = None; dur = collections.Counter(); mx = 0
for tt, d in ev:
    if last is not None and n > 0: dur[n] += tt - last
    n += d; last = tt; mx = max(mx, n)
tot = sum(dur.values()); hold = sum((t['tx'] - t['te']) for t in T) / N / 60
open_at = [sum(1 for u in T if u is not t and u['te'] < t['te'] < u['tx']) for t in T]
o += ['', '## ① 同時に持っている数', '', f'1 回あたり持っている時間：平均 {hold:.0f} 時間。同時に持っていた最大：{mx} 本。', '',
      '| 同時に持っている本数 | 何か持っている時間のうちの割合 |', '|---|---|']
for k in sorted(dur): o.append(f'| {k} 本 | {100 * dur[k] / tot:.1f}% |')
c = collections.Counter(min(x, 3) for x in open_at)
o += ['', '| 入った時に、ほかに持っていた本数 | 入りの割合 |', '|---|---|'] + [f"| {k if k < 3 else '3 本以上'}{' 本' if k < 3 else ''} | {100 * c[k] / N:.0f}%（{c[k]}） |" for k in sorted(c)]
# ② 同じ向きの重なり・③ 負けの重なり
P = []
for a, b in itertools.combinations(T, 2):
    if a['sym'] == b['sym'] or not (a['te'] < b['tx'] and b['te'] < a['tx']): continue
    ca, cb = cur(a['sym'], a['v']), cur(b['sym'], b['v']); com = set(ca) & set(cb)
    k = '同じ賭け（同じ通貨を同じ向き）' if any(ca[x] == cb[x] for x in com) else '逆の賭け（同じ通貨を逆向き）' if com else '関係なし（共通の通貨なし）'
    P.append((k, a, b, '・'.join(sorted((a['sym'], b['sym'])))))
pl = sum(t['r'] < 0 for t in T) / N
o += ['', '## ② 同時に持っていた 2 本の組（別の通貨どうし）', '', f'同時に持っていた組：{len(P)} 組（入り {N} 回に対して）。', '',
      '| 組の種類 | 組の数 | 両方負け | 両方勝ち | 片方だけ負け |', '|---|---|---|---|---|']
for k in ('同じ賭け（同じ通貨を同じ向き）', '逆の賭け（同じ通貨を逆向き）', '関係なし（共通の通貨なし）'):
    g = [(a, b) for kk, a, b, _ in P if kk == k]
    if not g: continue
    bl = sum(a['r'] < 0 and b['r'] < 0 for a, b in g); bw = sum(a['r'] >= 2 and b['r'] >= 2 for a, b in g)
    o.append(f'| {k} | {len(g)} | {100 * bl / len(g):.0f}% | {100 * bw / len(g):.0f}% | {100 * (len(g) - bl - bw) / len(g):.0f}% |')
o += ['', f'たまたま重なっただけなら「両方負け」は約 {100 * pl * pl:.0f}%（1 本が負ける割合 {100 * pl:.0f}% の 2 乗）。', '',
      '| 通貨の組（同じ賭けだけ） | 組の数 | 両方負け |', '|---|---|---|']
cc = collections.Counter(nm for k, a, b, nm in P if k.startswith('同じ'))
for nm, n_ in cc.most_common():
    g = [(a, b) for k, a, b, n2 in P if n2 == nm and k.startswith('同じ')]; o.append(f'| {nm} | {n_} | {100 * sum(a["r"] < 0 and b["r"] < 0 for a, b in g) / n_:.0f}% |')
# ③ DD（決済した順に R を足す）
def dd(g):
    g = sorted(g, key=lambda t: t['tx']); eq = np.cumsum([t['r'] for t in g]); pk = np.maximum.accumulate(np.r_[0, eq])[1:]; d = pk - eq; i = int(d.argmax())
    s = [t['r'] for t in g]; lose = 0; mlose = 0
    for r in s: lose = lose + 1 if r < 0 else 0; mlose = max(mlose, lose)
    return float(d.max()), mlose, pd.Timestamp(g[i]['tx'] * 60, unit='s').strftime('%Y-%m-%d')
o += ['', '## ③ 一番深い DD（決済した順に R を足した時、山からの一番深い下がり）', '', '| | 一番深い DD | 一番長い連敗 | 一番深かった日 |', '|---|---|---|---|']
for s, _ in PAIRS: d, ml, w = dd([t for t in T if t['sym'] == s]); o.append(f'| {s} だけ | −{d:.0f}R | {ml} 連敗 | {w} |')
d, ml, w = dd(T); o.append(f'| 4 通貨合わせて | −{d:.0f}R | {ml} 連敗 | {w} |')
day = collections.defaultdict(float); wk = collections.defaultdict(float)
for t in T: day[t['tx'] // 1440] += t['r']; wk[(t['tx'] // 1440 + 3) // 7] += t['r']
o += ['', f"4 通貨合わせて、1 日で一番負けた日：{min(day.values()):+.0f}R、1 週間で一番負けた週：{min(wk.values()):+.0f}R。", '']
# 比べ：重なりがなかったら（各通貨の決済を別の年の同じ日付に散らす代わりに、入り順をばらばらにして DD を 200 回）
rng = np.random.default_rng(1); R_ = np.array([t['r'] for t in T]); ds = []
for _ in range(200):
    eq = np.cumsum(rng.permutation(R_)); ds.append(float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()))
o += [f"比べ：同じ {N} 回の結果を、時間の重なりを無くして順番をばらばらにした場合の一番深い DD：中央 −{np.median(ds):.0f}R（200 回のうち 9 割は −{np.percentile(ds, 90):.0f}R まで）。実際の −{d:.0f}R がこれより深ければ、重なりで DD が深くなっている。", '']
# 比べ 2：各通貨の中の良い時期・悪い時期はそのままにして、通貨どうしの時間だけずらす（通貨ごとに 8 年の並びを別々に回してずらす）を 200 回
tl = sorted({t['tx'] for t in T}); U = {x: i / len(tl) for i, x in enumerate(tl)}; ds2 = []
for _ in range(200):
    sh = {s_: rng.random() for s_, _ in PAIRS}; g = sorted(T, key=lambda t: (U[t['tx']] + sh[t['sym']]) % 1.0); eq = np.cumsum([t['r'] for t in g])
    ds2.append(float((np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()))
o += [f"比べ 2：各通貨の中の良い時期・悪い時期はそのままに、通貨どうしの時間だけずらした場合：中央 −{np.median(ds2):.0f}R（9 割は −{np.percentile(ds2, 90):.0f}R まで）。実際がこれより深ければ、通貨どうしで悪い時期が重なっている。", '']
open(f'{ER}/results/uj21/overlap.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
