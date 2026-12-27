# 12/27 (user: 「全部振り分けて、おおむねの傾向をつかみたい。週足・日足・4H・1時間、両方の目線で、同じ形で」):
#  base results/<WNAME>/labels.json (labelwide.py, v4 as-of counts). Per TF: n波の中 in the entry's own view and in the opposite view; 2R (stop only), even / odd years.
import json, os, sys, pandas as pd
W = os.environ.get('WNAME', 'wide_ld'); HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', W, 'labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
def pc(a): return f"{round(100 * sum(x['mfe'] >= 2 for x in a) / len(a))}%" if a else '-'
def cell(s): return min(s['n'], 9) if s else None
TFN = {'W1': '週足', 'D1': '日足', 'H4': '4H', 'H1': '1時間'}
out = [f'# 入った時の波の位置（{W}、{len(L)} 件、全体 2R {pc(L)}）', '', 'n 波の中：奇数＝推進波の途中、偶数＝押しの中。9 は 9 波以上。2R は損切りだけ（決済なし）。件数 30 未満は *。', '']
for tf in ('W1', 'D1', 'H4', 'H1'):
    for side, nm in (('own', '入る向きの目線'), ('opp', '反対の目線')):
        out += [f'## {TFN[tf]}・{nm}', '', '| n 波の中 | 件数 | 2R | 偶数年 | 奇数年 |', '|---|---|---|---|---|']
        for n in list(range(1, 10)) + [None]:
            s = [x for x in L if cell(x['lab'][tf][side]) == n]
            if not s: continue
            ev = [x for x in s if yr(x['te']) % 2 == 0]; od = [x for x in s if yr(x['te']) % 2]
            out.append(f"| {('9 以上' if n == 9 else n) if n else 'なし（この目線のトレンドがない）'} | {len(s)}{' *' if len(s) < 30 else ''} | {pc(s)} | {pc(ev)} | {pc(od)} |")
        out.append('')
p = os.path.join(HERE, '..', 'results', f'wave_table_{W}.md'); open(p, 'w').write('\n'.join(out)); print('\n'.join(out))
