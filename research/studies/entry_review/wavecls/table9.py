# 12/27 (user: 「狙う波でまとめる。7 以上じゃなくて 7、9 以上。日足・4H・1時間を掛け合わせて全部細分化。数は少なくなってもいい」):
#  target wave in a view: n odd → n (continuation), n even → n+1 (from the pullback). Groups 1 / 3 (2・3) / 5 (4・5) / 7 (6・7) / 9 以上 (8+) / なし.
#  Tables: each TF × both views; D1 × H4; D1 × H4 × H1 (entry's own view). Every cell shown; * = under 30 trades.
import json, os, pandas as pd
W = os.environ.get('WNAME', 'wide_ld'); HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', W, 'labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
r2 = lambda a: sum(x['mfe'] >= 2 for x in a) / len(a) if a else None
pc = lambda a: f"{round(100 * r2(a))}%" if a else '-'
ORD = ['1', '3', '5', '7', '9 以上', 'なし']
def tg(s):
    if not s: return 'なし'
    t = s['n'] if s['n'] % 2 else s['n'] + 1
    return '9 以上' if t >= 9 else str(t)
TFN = {'W1': '週足', 'D1': '日足', 'H4': '4H', 'H1': '1時間'}
def rows(keyf, n):
    C = {}
    for x in L: C.setdefault(keyf(x), []).append(x)
    o = []
    for k in sorted(C, key=lambda k: [ORD.index(a) for a in k]):
        s = C[k]; ev = [x for x in s if yr(x['te']) % 2 == 0]; od = [x for x in s if yr(x['te']) % 2]
        tag = ''
        if len(s) >= 30 and r2(ev) < 0.26 and r2(od) < 0.26: tag = '**両方で悪い**'
        elif len(s) >= 30 and r2(ev) > 0.38 and r2(od) > 0.38: tag = '**両方で良い**'
        o.append('| ' + ' | '.join(k) + f" | {len(s)}{' *' if len(s) < 30 else ''} | {pc(s)} | {pc(ev)} | {pc(od)} | {tag} |")
    return o
H = lambda cols: ['| ' + ' | '.join(cols) + ' | 件数 | 2R | 偶数年 | 奇数年 | |', '|' + '---|' * (len(cols) + 5)]
out = [f'# 狙う波で分けた表（{W}、{len(L)} 件、全体 2R {pc(L)}）', '',
       '狙う波：n 波の中が奇数なら n（その波の続き）、偶数なら n+1（押しの後の次の波）。3＝2・3 波の中、5＝4・5、7＝6・7、9 以上＝8 以上。', '* は 30 件未満。2R は損切りだけ。', '']
for tf in ('W1', 'D1', 'H4', 'H1'):
    for sd, nm in (('own', '入る向きの目線'), ('opp', '反対の目線')):
        out += [f'## {TFN[tf]}・{nm}', ''] + H(['狙う波']) + rows(lambda x: (tg(x['lab'][tf][sd]),), 1) + ['']
out += ['## 日足 × 4H（入る向きの目線）', ''] + H(['日足', '4H']) + rows(lambda x: (tg(x['lab']['D1']['own']), tg(x['lab']['H4']['own'])), 2) + ['']
out += ['## 日足 × 4H × 1時間（入る向きの目線）', ''] + H(['日足', '4H', '1時間']) + rows(lambda x: tuple(tg(x['lab'][tf]['own']) for tf in ('D1', 'H4', 'H1')), 3)
p = os.path.join(HERE, '..', 'results', f'wave_target_{W}.md'); open(p, 'w').write('\n'.join(out) + '\n'); print(p)
print('\n'.join(l for l in out if '両方で' in l or l.startswith('##')))
