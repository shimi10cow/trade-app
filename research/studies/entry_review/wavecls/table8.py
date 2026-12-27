# 12/27 (user: 「日足と 4時間だけ、か日足・4時間・1時間で。今の削る順番と照らし合わせて、どこを優先するか」):
#  entry's own view, n grouped 1・2 / 3・4 / 5・6 / 7 以上 / なし. Tables: D1×H4, then D1×H4×H1 (30+ trades), bad = below 26% in both even and odd years.
import json, os, pandas as pd
W = os.environ.get('WNAME', 'wide_ld'); HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', W, 'labels.json')))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
r2 = lambda a: sum(x['mfe'] >= 2 for x in a) / len(a) if a else None
pc = lambda a: f"{round(100 * r2(a))}%" if a else '-'
g = lambda s: 'なし' if not s else ('1・2' if s['n'] <= 2 else '3・4' if s['n'] <= 4 else '5・6' if s['n'] <= 6 else '7 以上')
def table(tfs, head, mn):
    C = {}
    for x in L: C.setdefault(tuple(g(x['lab'][tf]['own']) for tf in tfs), []).append(x)
    o = ['| ' + ' | '.join(head) + ' | 件数 | 2R | 偶数年 | 奇数年 | |', '|' + '---|' * (len(tfs) + 5)]
    for k, s in sorted(C.items(), key=lambda kv: -r2(kv[1])):
        if len(s) < mn: continue
        ev = [x for x in s if yr(x['te']) % 2 == 0]; od = [x for x in s if yr(x['te']) % 2]
        tag = '**両方で悪い**' if r2(ev) < 0.26 and r2(od) < 0.26 else ('両方で良い' if r2(ev) > 0.38 and r2(od) > 0.38 else '')
        o.append('| ' + ' | '.join(k) + f" | {len(s)} | {pc(s)} | {pc(ev)} | {pc(od)} | {tag} |")
    few = [s for s in C.values() if len(s) < mn]
    return o + [f'\n{mn} 件未満のマス：{len(few)}（合計 {sum(map(len, few))} 件）', '']
out = [f'# 日足 × 4H（× 1時間）（{W}、{len(L)} 件、全体 2R {pc(L)}、入る向きの目線）', '', '## 日足 × 4H', ''] + table(('D1', 'H4'), ('日足', '4H'), 30)
out += ['## 日足 × 4H × 1時間', ''] + table(('D1', 'H4', 'H1'), ('日足', '4H', '1時間'), 30)
p = os.path.join(HERE, '..', 'results', f'wave_d1h4h1_{W}.md'); open(p, 'w').write('\n'.join(out)); print('\n'.join(out))
