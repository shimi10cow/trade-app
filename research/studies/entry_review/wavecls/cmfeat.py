# 12/31 cmfeat: あなた「急激に下落した所での入りは避けるべき。それが 12 時間でいいかは疑うべき。水平線を割ってきてる入りは何回も良くないと出してる。どれぐらい割ったらいいかは深掘りすべき。今まで『速すぎ・強すぎ』と何回もコメントしてたと思うから、その特徴を漁ってほしい」
#  → results/eu21c/cmfeat.md（読むだけ）。書き込み（db/whynot_20261230f.jsonl）から A「直前の動きが速い・強い」B「線（水平線など）を割った」を集め（cm_fast_break.json）、
#  今のユーロドルの入り（eu21c all.json）のうち、同じ向きで時刻が 6 時間以内のものに結びつける（古いルールの入りは今の入りと 1 対 1 で合わないので、合ったものだけ）。
#  結びついた入りの数字が、ユーロドルの全部の入りの中で何 % の所にあるか（順位、50 ＝真ん中、90 ＝上から 1 割）を、時間の長さを変えて出す。
import json, sys, numpy as np, pandas as pd
SP = '/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0, SP); from rvlib import server_to_jst_min
ER = '/home/user/trade-app/research/studies/entry_review'
C = json.load(open(f'{ER}/results/eu21c/cm_fast_break.json')); A = [e for e in json.load(open(f'{ER}/results/eu21c/all.json')) if e['dup'] == 1]
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); X = m.resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
MJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index)) + 15); H, L, Cc = X.h.values, X.l.values, X.c.values
WS = (1, 2, 3, 4, 6, 12, 24)
def feat(e):
    v, a4, i0 = e['v'], e['a4'], MJ.searchsorted(e['t0']); o = {}
    for w in WS:
        j = MJ.searchsorted(e['t0'] - w * 60); o[f'動き {w}h'] = float(-v * (Cc[i0] - Cc[j]) / a4)   # + ＝線に向かって動いた
    j = MJ.searchsorted(e['t0'] - 12 * 60); c = Cc[j:i0 + 1]
    for w in (1, 2, 4):
        k = 4 * w; o[f'12h の中の一番速い {w}h'] = float(max((-v * (c[i + k] - c[i]) for i in range(len(c) - k)), default=0) / a4)
    o['線を越えた深さ（触れてから入るまで）'] = e['f'].get('brk'); o['線を越えていた深さ（触れる前 24h）'] = e['f'].get('pre24')
    return o
FE = [feat(e) for e in A]; K = list(FE[0])
def pct(k, x): v = np.array([f[k] for f in FE if f[k] is not None]); return 100 * np.mean(v < x)
t0 = np.array([e['t0'] for e in A]); v_ = np.array([e['v'] for e in A])
o = ['# 「速すぎ・強すぎ」「線を割った」と書いた入りの数字（ユーロドル）', '', '順位：ユーロドルの全部の入り（' + str(len(A)) + ' 件）の中で何 % の所か。50 ＝真ん中、80 以上＝上から 2 割に入る。', '']
for g, nm in (('A', 'A 直前の動きが速い・強い'), ('B', 'B 線を割った')):
    rows = []
    for c in C:
        if c['g'] != g or c['sym'] != 'EURUSD' or not c['t']: continue
        d = np.where(v_ == c['s'], abs(t0 - c['t']), 1e9); i = int(d.argmin())
        if d[i] > 360: continue
        f = FE[i]; rows.append((c, A[i], {k: pct(k, f[k]) if f[k] is not None else None for k in K}))
    o += [f'## {nm}：結びついた {len(rows)} 件', '', '| 数字 | 順位の真ん中 | 上から 2 割に入った件数 |', '|---|---|---|']
    for k in K:
        ps = [r[2][k] for r in rows if r[2][k] is not None]
        if ps: o.append(f'| {k} | {np.median(ps):.0f} | {sum(p >= 80 for p in ps)}/{len(ps)} |')
    o += ['', '| 書き込み | 入り | 1h | 2h | 4h | 12h | 一番速い 1h | 一番速い 2h | 越えた深さ | 書き込み（はじめ） |', '|---|---|---|---|---|---|---|---|---|---|']
    for c, e, p in rows:
        q = lambda k: f"{p[k]:.0f}" if p[k] is not None else '—'
        o.append(f"| {c['id'][:28]} | {pd.Timestamp(int(e['t0'])*60, unit='s'):%Y-%m-%d %H:%M} | {q('動き 1h')} | {q('動き 2h')} | {q('動き 4h')} | {q('動き 12h')} | {q('12h の中の一番速い 1h')} | {q('12h の中の一番速い 2h')} | {q('線を越えた深さ（触れてから入るまで）')} | {c['note'].replace(chr(10),' ').replace('|','／')[:40]} |")
    o.append('')
open(f'{ER}/results/eu21c/cmfeat.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
