# 12/27 (user: 「3 つがいい、週足・日足・4時間。任せる」「明らかに効いていない所は削っていく」):
#  1) cut candidates: single TF × view × n波の中 with 30+ trades, 2R below 26% in BOTH even and odd years (or above 40% in both = keep-side)
#  2) the long-term frame: W1 × D1 × H4 in the entry's own view, n grouped 1・2 / 3・4 / 5+ / なし; cells with 30+ trades
import json, os, itertools, pandas as pd
W = os.environ.get('WNAME', 'wide_ld'); HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', W, 'labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
r2 = lambda a: sum(x['mfe'] >= 2 for x in a) / len(a) if a else None
pc = lambda a: f"{round(100 * r2(a))}%" if a else '-'
TFN = {'W1': '週足', 'D1': '日足', 'H4': '4H', 'H1': '1時間'}; SN = {'own': '入る向き', 'opp': '反対'}
nb = lambda s: min(s['n'], 9) if s else 0
out = [f'# 削る候補と長い足の枠（{W}、{len(L)} 件、全体 2R {pc(L)}）', '', '## 1. 一つの時間足で、偶数年・奇数年の両方で悪い所（2R 26% 未満、30 件以上）', '',
       '| 時間足 | 目線 | n 波の中 | 件数 | 2R | 偶数年 | 奇数年 |', '|---|---|---|---|---|---|---|']
good = []
for tf in TFN:
    for sd in SN:
        for n in range(0, 10):
            s = [x for x in L if nb(x['lab'][tf][sd]) == n]
            if len(s) < 30: continue
            ev = [x for x in s if yr(x['te']) % 2 == 0]; od = [x for x in s if yr(x['te']) % 2]
            row = f"| {TFN[tf]} | {SN[sd]} | {('9 以上' if n == 9 else n) if n else 'なし'} | {len(s)} | {pc(s)} | {pc(ev)} | {pc(od)} |"
            if r2(ev) < 0.26 and r2(od) < 0.26: out.append(row)
            if r2(ev) > 0.40 and r2(od) > 0.40: good.append(row)
out += ['', '## 2. 両方の年で良い所（2R 40% 超）', '', '| 時間足 | 目線 | n 波の中 | 件数 | 2R | 偶数年 | 奇数年 |', '|---|---|---|---|---|---|---|'] + good
g = lambda s: 'なし' if not s else ('1・2' if s['n'] <= 2 else '3・4' if s['n'] <= 4 else '5 以上')
out += ['', '## 3. 長い足の枠：週足 × 日足 × 4H（入る向きの目線、30 件以上）', '', '| 週足 | 日足 | 4H | 件数 | 2R | 偶数年 | 奇数年 |', '|---|---|---|---|---|---|---|']
C = {}
for x in L: C.setdefault(tuple(g(x['lab'][tf]['own']) for tf in ('W1', 'D1', 'H4')), []).append(x)
for k, s in sorted(C.items(), key=lambda kv: -r2(kv[1])):
    if len(s) < 30: continue
    ev = [x for x in s if yr(x['te']) % 2 == 0]; od = [x for x in s if yr(x['te']) % 2]
    out.append(f"| {k[0]} | {k[1]} | {k[2]} | {len(s)} | {pc(s)} | {pc(ev)} | {pc(od)} |")
out.append(f"\n30 件未満のマス：{sum(1 for s in C.values() if len(s) < 30)}（合計 {sum(len(s) for s in C.values() if len(s) < 30)} 件）")
p = os.path.join(HERE, '..', 'results', f'wave_cut_{W}.md'); open(p, 'w').write('\n'.join(out)); print('\n'.join(out))
