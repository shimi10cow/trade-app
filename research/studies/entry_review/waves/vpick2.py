# 12/26: choose the as-known-then review items from vstudy runs: per timeframe, the longest runs of each kind of difference,
# spread over years, windows not overlapping; plus one place where both agree (control) and one Dow-confirm lag.
import os, sys, json, random, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import paths
R = json.load(open(f'{paths.OUT}/vruns.json')); ST = json.load(open(f'{paths.OUT}/vstudy.json'))
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M'); y = lambda t: pd.Timestamp(t * 60, unit='s').year
SPAN = {'W1': 3 * 365, 'D1': 400, 'H4': 50, 'H1': 12}; MIN = {'W1': 2006, 'D1': 2005, 'H4': 2005, 'H1': 2005}
NUM = {'org': 2, 'extra': 2, 'behind': 1}
VW = {1: '買い', -1: '売り'}
def note(c, x, a=None, h=None):
    v = VW[x['v']]
    if c == 'org': return f"{v}目線：あとから見ると {d(x['ho'])[:10]} から数え直している。この時点では、まだ前の起点 {d(x['ao'])[:10]} から数えている（数え直す理由が、この時点ではまだ見えていない）。この時点で、もう数え直す？"
    if c == 'extra': return f"{v}目線：この時点では {x['pair'][0]} 波の所まで来ているが、あとから見ると {x['pair'][1]} 波（あとで 1 つの波にまとめられる）。この時点の数えとして、これで自然？"
    if c == 'behind': return f"{v}目線：あとから見ると {x['pair'][1]} 波だが、この時点ではまだ {x['pair'][0]} 波（その前の押しを、まだ波として数えていない）。この時点で {x['pair'][1]} 波と見る？"
    if c == 'agree': return f"{v}目線：あとから見た数えと同じ所（確認用）"
    if c == 'lag': return f"{v}目線：あとから見るともう {h} 波（押し）に入っているが、ダウの点がまだ確定していないので、この時点では {a} 波の途中。この時点で押しと見る？"
KB = ' 【決まりの確認】あとから見ると、11-29 の押しが 10-15 の押し（4）より下まで来たので「同じ所まで戻った押しは 1 つの調整」の決まりで、10-21 の高値（前の高値より 5 ATR 以上上）は波として数えなくなり、4＝11-29・5＝12-13 になる。この決まり、ここでも合ってる？'
picks = []
for tf in ('W1', 'D1', 'H4', 'H1'):
    used = []
    ok = lambda t: y(t) >= MIN[tf] and y(t) not in (2008, 2015, 2020) and all(abs(t - u) > SPAN[tf] * 1440 * 0.6 for u in used)
    for c, k in NUM.items():
        for x in sorted([x for x in R if x['tf'] == tf and x['c'] == c], key=lambda x: -(x['t1'] - x['t0'])):
            if k == 0: break
            t = x['t0'] + (x['t1'] - x['t0']) // 2; t = min((r[0] for r in ST if r[1] == tf and r[0] >= t), default=None)
            if t is None or not ok(t): continue
            used.append(t); picks.append([tf, d(t), note(c, x), x['v']]); k -= 1
    random.seed(tf)
    for c in ('agree', 'lag'):
        if c == 'lag' and tf == 'W1': continue
        C = [r for r in ST if r[1] == tf and r[5] != 0 and r[4] == r[6] and ((c == 'agree' and r[3] == r[5] and r[3] >= 3) or (c == 'lag' and r[3] == 1 and r[5] == 2)) and ok(r[0])]
        if C: r = random.choice(C); used.append(r[0]); picks.append([tf, d(r[0]), note(c, dict(v=r[2]), r[3], r[5]), r[2]])
picks.sort(key=lambda p: (['W1', 'D1', 'H4', 'H1'].index(p[0]), p[1]))
picks = [p for p in picks if not (p[0] == 'W1' and p[1].startswith('2010-06')) and not (p[0] == 'H1' and p[1].startswith('2016-10'))]   # 2016-10: same situation as 2016-09   # a weekly bar not closed yet (one-week lag only)
for p in picks:
    if p[0] == 'H4' and p[1].startswith('2019-11-11'): p[2] += KB
json.dump(picks, open(f'{paths.OUT}/picks_now1.json', 'w'), ensure_ascii=False, indent=0)
for p in picks: print(p[0], p[1], p[2][:70])
print(len(picks))
