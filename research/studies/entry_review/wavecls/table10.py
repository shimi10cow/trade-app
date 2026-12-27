# 12/27 (user: 「入る向きの狙う波 × 反対の目線で今何波の中か、の組でまとめる。反対の目線で今何波にいるかはすごく必要」):
#  per TF (W1, D1, H4, H1): own target wave (1/3/5/7/9 以上/なし) × opposite view n波の中 (1..8, 9 以上, なし). Every cell; * = under 30 trades.
import json, os, pandas as pd
W = os.environ.get('WNAME', 'wide_ld'); HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', W, 'labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
r2 = lambda a: sum(x['mfe'] >= 2 for x in a) / len(a) if a else None
pc = lambda a: f"{round(100 * r2(a))}%" if a else '-'
def tg(s):
    if not s: return 'なし'
    t = s['n'] if s['n'] % 2 else s['n'] + 1
    return '9 以上' if t >= 9 else str(t)
nn = lambda s: 'なし' if not s else ('9 以上' if s['n'] >= 9 else str(s['n']))
OT = ['1', '3', '5', '7', '9 以上', 'なし']; ON = [str(i) for i in range(1, 9)] + ['9 以上', 'なし']
TFN = {'W1': '週足', 'D1': '日足', 'H4': '4H', 'H1': '1時間'}
out = [f'# 入る向きの狙う波 × 反対の目線で何波の中か（{W}、{len(L)} 件、全体 2R {pc(L)}）', '',
       '狙う波：入る向きの目線で n 波の中が奇数なら n、偶数なら n+1。反対の目線：その目線で今何波の中か（偶数＝その目線の押しの中、奇数＝その目線の推進の途中）。* は 30 件未満。2R は損切りだけ。', '']
hits = []
for tf in ('W1', 'D1', 'H4', 'H1'):
    out += [f'## {TFN[tf]}', '', '| 入る向きの狙う波 | 反対の目線 | 件数 | 2R | 偶数年 | 奇数年 | |', '|---|---|---|---|---|---|---|']
    for a in OT:
        for b in ON:
            s = [x for x in L if tg(x['lab'][tf]['own']) == a and nn(x['lab'][tf]['opp']) == b]
            if not s: continue
            ev = [x for x in s if yr(x['te']) % 2 == 0]; od = [x for x in s if yr(x['te']) % 2]
            tag = ''
            if len(s) >= 30 and r2(ev) < 0.26 and r2(od) < 0.26: tag = '**両方で悪い**'
            elif len(s) >= 30 and r2(ev) > 0.38 and r2(od) > 0.38: tag = '**両方で良い**'
            row = f"| {a} | {b} | {len(s)}{' *' if len(s) < 30 else ''} | {pc(s)} | {pc(ev)} | {pc(od)} | {tag} |"
            out.append(row)
            if tag: hits.append(f"| {TFN[tf]} {row[1:]}")
    out.append('')
out = out[:3] + ['## 両方の年で同じ向きに出たマス（30 件以上）', '', '| 時間足 | 入る向きの狙う波 | 反対の目線 | 件数 | 2R | 偶数年 | 奇数年 | |', '|---|---|---|---|---|---|---|---|'] + hits + [''] + out[3:]
p = os.path.join(HERE, '..', 'results', f'wave_ownopp_{W}.md'); open(p, 'w').write('\n'.join(out) + '\n'); print('\n'.join(hits))
