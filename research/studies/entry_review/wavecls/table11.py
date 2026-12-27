# 12/27 段 D (user: 「エリアによって、この条件で入っていいかは変わる」): area (4H own target wave; and 日足 own target) × ground type.
#  Ground groups: 推進TL 1時間だけ / 推進TL 4H・日足だけ / 砦 / 前の高値 / 出入口 / 2回止まった (an entry with several grounds counts in each).
import json, os, pandas as pd
W = os.environ.get('WNAME', 'wide_ld'); HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', W, 'labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
r2 = lambda a: sum(x['mfe'] >= 2 for x in a) / len(a) if a else None
def pc(a): return f"{round(100 * r2(a))}%{'*' if len(a) < 30 else ''} ({len(a)})" if a else '-'
def tg(s):
    if not s: return 'なし'
    t = s['n'] if s['n'] % 2 else s['n'] + 1
    return '9 以上' if t >= 9 else str(t)
G = {'推進TL 1時間だけ': lambda p: p == {'推進TL H1'}, '推進TL 4H・日足（水平線なし）': lambda p: all(q.startswith('推進TL') for q in p) and p != {'推進TL H1'},
     '砦': lambda p: '砦' in p, '前の高値': lambda p: '前の高値' in p, '出入口': lambda p: '出入口' in p, '2回止まった': lambda p: '2回止まった' in p}
ORD = ['1', '3', '5', '7', '9 以上', 'なし']
out = [f'# エリア × 根拠の種類（{W}、{len(L)} 件、全体 2R {round(100 * r2(L))}%）', '', 'マス：2R（件数）。* は 30 件未満。偶数年・奇数年は下の表。根拠が 2 つ以上ある入りは、それぞれに数える。', '']
for tf, nm in (('H4', '4H'), ('D1', '日足')):
    for half, f in (('全部', lambda x: True), ('偶数年', lambda x: yr(x['te']) % 2 == 0), ('奇数年', lambda x: yr(x['te']) % 2 == 1)):
        out += [f'## {nm}の入る向きの狙う波 × 根拠（{half}）', '', '| 狙う波 | ' + ' | '.join(G) + ' |', '|' + '---|' * (len(G) + 1)]
        for t in ORD:
            row = []
            for g, gf in G.items():
                s = [x for x in L if f(x) and tg(x['lab'][tf]['own']) == t and gf(set(x['line'].split('・')))]
                row.append(pc(s))
            out.append(f'| {t} | ' + ' | '.join(row) + ' |')
        out.append('')
p = os.path.join(HERE, '..', 'results', f'wave_ground_{W}.md'); open(p, 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[:14]))
