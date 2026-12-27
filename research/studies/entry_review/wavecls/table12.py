# 12/27 range tables (rangelab.py): 4H / 日足 state × 2R, both years; 抜け split by direction and n; × なし cells split by range.
import json, os, pandas as pd
W = os.environ.get('WNAME', 'wide_std'); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', W)
R = {(x['te'], x['v']): x for x in json.load(open(f'{D}/range.json'))}; L = json.load(open(f'{D}/labels.json'))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
def pc(a): return (f"{round(100 * sum(x['mfe'] >= 2 for x in a) / len(a))}%（{len(a)}{'*' if len(a) < 30 else ''}）") if a else '-'
ev = lambda a: f"{pc(a)} | {pc([x for x in a if yr(x['te']) % 2 == 0])} | {pc([x for x in a if yr(x['te']) % 2])}"
def st(x, tf):
    g = R[(x['te'], x['v'])]['rg'][tf]; s = g['st']
    if s in ('抜け', 'トレンド'): s += ('・同じ向き' if g['w'] == x['v'] else '・逆向き') + ('（3 波）' if g['n'] == 3 else '（4・5 波）' if g['n'] <= 5 else '（6 波以上）')
    return s
tg = lambda s: 'なし' if not s else str(min(9, s['n'] if s['n'] % 2 else s['n'] + 1))
out = [f'# レンジの印（{W}、{len(L)} 件）', '', 'レンジ中：両方の目線の最後の 2 回の数えが 2 波までで途切れた。抜け：今の数えが 3 波以上で、その前の 2 回が 2 波までで途切れていた。同じ向き＝入る向きと同じ向きに抜けた・続いている。', '']
for tf, nm in (('H4', '4H'), ('D1', '日足')):
    out += [f'## {nm}', '', '| 状態 | 2R（件数） | 偶数年 | 奇数年 |', '|---|---|---|---|']
    for s in sorted({st(x, tf) for x in L}):
        out.append(f'| {s} | ' + ev([x for x in L if st(x, tf) == s]) + ' |')
    out += ['', f'### {nm}：反対の目線が「なし」の入りを、{nm}のレンジで分ける', '', '| 時間足の「× なし」 | レンジ中 | 抜け | トレンド | トレンド中の押し |', '|---|---|---|---|---|']
    for wtf, wn in (('H1', '1時間'), ('H4', '4H'), ('D1', '日足'), ('W1', '週足')):
        a = [x for x in L if not x['lab'][wtf]['opp']]
        out.append(f'| {wn} | ' + ' | '.join(pc([x for x in a if R[(x['te'], x['v'])]['rg'][tf]['st'] == k]) for k in ('レンジ中', '抜け', 'トレンド', 'トレンド中の押し')) + ' |')
    out.append('')
p = os.path.join(D, '..', f'range_{W}.md'); open(p, 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
