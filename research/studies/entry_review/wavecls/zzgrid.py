# 12/28 (user: 「最適解を探してもいい。今の値にこだわる必要はない」「OK、それで回してみて」): new M15 trigger (TRIGN=1 REARM=1), 4 years (2010・2013・2017・2023),
#  the M15 highs/lows by 0.5 x ATR4 (trign/) and by ZZM x M15 ATR7 = 1.3・1.6・1.9 (trign_m/)・2.2・2.5 (trign_z*/). Same flags otherwise. → results/zzgrid_4y.md
#  「1 回あたり」= 2R で利確・1R で損切りとした時の 1 回の平均 R（2R 率 × 3 − 1）。2R に届く前に損切りに掛かった物は mfe < 2。
import json, statistics as st, datetime
SP = '/tmp/claude-0/s/784052288241/scratchpad'; YS = (2010, 2013, 2017, 2023)
SET = [('0.5 ATR4', 'trign'), ('1.3 ATR7', 'trign_z1.3'), ('1.6 ATR7', 'trign_z1.6'), ('1.9 ATR7', 'trign_m'), ('2.2 ATR7', 'trign_z2.2'), ('2.5 ATR7', 'trign_z2.5')]
D = {n: [e for y in YS for e in json.load(open(f'{SP}/{d}/wide_{y}.json'))] for n, d in SET}
def cell(g):
    if not g: return '—'
    p = sum(e['mfe'] >= 2 for e in g) / len(g); return f"{round(100 * p)}%（{len(g)}）{3 * p - 1:+.2f}"
kind = lambda e: 'ダブル' if 'ダブル' in e['trig'] else 'ダウ転換'
L = ['# M15 の高値・安値の幅を 6 つ比べる（新しい決まり、4 年）', '', 'セルは「2R（件数）1 回あたりの R」。1 回あたり＝2R で利確・1R で損切りとした時（2R 率 × 3 − 1）。', '',
     '## 全体', '', '| 幅 | 2R（件数）1 回あたり | 損切り幅（中央、ATR4） | 触れてから入るまで（中央、時間） | ダブルの割合 |', '|---|---|---|---|---|']
for n, _ in SET:
    g = D[n]; L.append(f"| {n} | {cell(g)} | {st.median(e['Ra4'] for e in g):.2f} | {st.median((e['te'] - e['t0']) / 60 for e in g):.1f} | {round(100 * sum(kind(e) == 'ダブル' for e in g) / len(g))}% |")
def tab(title, keyf):
    ks = []
    for n, _ in SET:
        for e in D[n]:
            for k in keyf(e):
                if k not in ks: ks.append(k)
    ks.sort(key=lambda k: -sum(k in keyf(e) for e in D['1.9 ATR7']))
    L.extend(['', f'## {title}', '', '| | ' + ' | '.join(n for n, _ in SET) + ' |', '|---' * (len(SET) + 1) + '|'])
    for k in ks: L.append(f'| {k} | ' + ' | '.join(cell([e for e in D[n] if k in keyf(e)]) for n, _ in SET) + ' |')
tab('形', lambda e: [kind(e)])
tab('根拠（1 つの入りが複数に入る）', lambda e: e['line'].split('・'))
tab('年', lambda e: [str(datetime.datetime.fromtimestamp(e['te'] * 60, datetime.UTC).year)])
tab('売り買い', lambda e: ['買い' if e['v'] > 0 else '売り'])
open('results/zzgrid_4y.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
# 12/28 (user: 「0.5 が効くエリアだったりとか、その波の数だったりとか、水平線なのかどうかとか、そのあたりも見ていいかもね」):
#  線の種類 = 根拠が水平線だけ／TL だけ／両方。波 = その足の今の数え（自分の向き。推進 n = n 波の途中、押し n = n 波の後の押し）、入った時点で分かる物。
LB = {(x['te'], x['v']): x for x in json.load(open('results/zgrid_all/labels.json'))}
def ltype(e):
    p = e['line'].split('・'); t = any('TL' in z for z in p); h = any('TL' not in z for z in p)
    return ['水平線と TL 両方' if t and h else 'TL だけ' if t else '水平線だけ']
def wv(tf):
    def f(e):
        x = LB.get((e['te'], e['v'])); s = x and x['lab'].get(tf, {}).get('own')
        if not s: return ['数えなし']
        n = s['n']; return [f"{s['ph']} {n if n <= 5 else '6 以上'}"]
    return f
def area(e):   # どこで入ったか：D1 と H4 の自分の向きの数えが揃っているか
    x = LB.get((e['te'], e['v']))
    if not x: return ['—']
    d, h = x['lab'].get('D1', {}).get('own'), x['lab'].get('H4', {}).get('own'); o = x['lab'].get('H4', {}).get('opp')
    return ['H4 が自分の向きで数えている' + ('・日足も' if d else '・日足は数えなし') if h else ('H4 は反対の向きだけ数えている' if o else 'H4 は数えなし')]
L2 = []
_L = L; L = L2
tab('線の種類', ltype); tab('エリア（入った時の D1・H4 の数え）', area)
for tf in ('D1', 'H4', 'H1'): tab(f'波（{tf} の今の数え、自分の向き）', wv(tf))
L = _L
open('results/zzgrid_4y.md', 'a').write('\n'.join(L2) + '\n'); print('\n'.join(L2))
