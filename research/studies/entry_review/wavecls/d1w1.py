# 12/30 あなた「まず日足 1波から。4H のダウが上昇転換しているかは大きい。1時間が転換して 15 分の転換で入る、ギリギリの逆張りならまだワンチャン。4H の何波か、その中の 1時間の波も」
#  → 2 段目の後（full21 keep2a）で、日足が自分の向きの 1波の入りを分ける（読むだけ）→ results/full21/d1w1.md
import json
ER = '/home/user/trade-app/research/studies/entry_review'; R = f'{ER}/results/full21'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
E = [e for e in A if (e['t0'], e['te'], e['v']) in K]; D = [e for e in E if own(e, 'D1') == 1]
wv = lambda e, tf: (lambda n: '数えなし' if not n else f'{n}波' if n < 5 else '5波以上')(own(e, tf))
dw = lambda x: '自分の向き' if x == 1 else '逆向き'
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
def tab(title, f, rows=None):
    ks = rows or sorted({f(e) for e in D}); return [f'### {title}', '', '| | 2R |', '|---|---|'] + [f'| {k} | {cell([e for e in D if f(e) == k])} |' for k in ks] + ['']
def cross(title, f, g, rk, ck):
    o = [f'### {title}', '', '| ' + ' | '.join([''] + ck) + ' |', '|' + '---|' * (len(ck) + 1)]
    for r in rk: o.append('| ' + ' | '.join([r] + [cell([e for e in D if f(e) == r and g(e) == c]) for c in ck]) + ' |')
    return o + ['']
W = ['1波', '2波', '3波', '4波', '5波以上', '数えなし']
place = lambda e: '出入口（4H 転換の所）' if '出入口' in e['hk'] else ('線は TL だけ' if all(k.startswith('推進TL') for k in e['hk'].split('・')) else 'ほかの水平線')
run = lambda e: (lambda x: '—（日足が逆向き）' if x is None else '1 未満' if x < 1 else '1〜2' if x < 2 else '2〜3' if x < 3 else '3 以上')(e['d1run'] if e['d1'] == 1 else None)
out = [f'# 日足 1波の入りを分ける（2 段目の後、{len(D)} 件）', '', f'比べ：2 段目の後 全部 {cell(E)}／日足 1波 {cell(D)}／日足 1波以外 {cell([e for e in E if own(e, "D1") != 1])}', '',
       '4H・1時間・日足のダウ＝入る時のダウの向き（自分の向き＝買いなら上昇）。波＝自分の向きの波の数え。', '']
out += cross('4H のダウ × 1時間のダウ', lambda e: dw(e['h4']), lambda e: dw(e['h1']), ['自分の向き', '逆向き'], ['自分の向き', '逆向き'])
out += tab('日足のダウ', lambda e: dw(e['d1']))
out += tab('4H の波（自分の向き）', lambda e: wv(e, 'H4'), W)
out += cross('4H のダウ × 4H の波', lambda e: dw(e['h4']), lambda e: wv(e, 'H4'), ['自分の向き', '逆向き'], W)
out += tab('1時間の波（自分の向き）', lambda e: wv(e, 'H1'), W)
out += cross('4H の波 × 1時間の波', lambda e: wv(e, 'H4'), lambda e: wv(e, 'H1'), W, W)
out += tab('触れた所', place)
out += cross('触れた所 × 4H のダウ', place, lambda e: dw(e['h4']), sorted({place(e) for e in D}), ['自分の向き', '逆向き'])
out += tab('日足の起点からの伸び（日足 ATR）', run)
out += tab('週足の波（自分の向き）', lambda e: wv(e, 'W1'), W)
open(f'{R}/d1w1.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
