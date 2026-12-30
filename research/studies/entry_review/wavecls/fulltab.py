# 12/29 (user: 「MA とかも含めて今まで取ってきたやつは引き続き変えずに記録して、エリアも含めて全部場合分けできるようにしておいて。今後はそれをベースに」):
#  one run (WNAME) → results/<WNAME>/all.json (every entry with every record, for later cuts) + results/<WNAME>/tables.md.
#  Line type = the lines touched (hk: these set the M15 size and bottom), not the renamed e['line']. Records: wide.json + labels.json (W1/D1/H4/H1 waves) + h1ma.json + feat.json.
#  Added here: dup = order among entries on the same entry bar and side (1 = earliest touch), nopen = earlier same-side entries still open at this entry (not stopped, not at 2R yet).
import json, os, datetime, collections
SYM = os.environ.get('SYM', 'EURUSD')   # 12/30 通貨（初期 EURUSD、あなた「AUDUSD もユーロドルと全く同じで」）
W = os.environ['WNAME']; R = f'results/{W}'
E = json.load(open(f'{R}/wide.json')); F = json.load(open(f'{R}/feat.json')); MA = json.load(open(f'{R}/h1ma.json'))
LB = collections.defaultdict(list)
for x in json.load(open(f'{R}/labels.json')): LB[(x['te'], x['v'])].append(x)
import sys; sys.path.insert(0, '/tmp/claude-0/s/784052288241/scratchpad'); import numpy as np, pandas as pd
from rvlib import server_to_jst_min
m = pd.read_pickle(f'/tmp/claude-0/s/784052288241/scratchpad/{SYM}_long_server.pkl'); X = m.resample('15min').agg({'h': 'max', 'l': 'min'}).dropna()
MJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index)) + 15); H, L = X.h.values, X.l.values
def until(e):   # minute the trade ends at 2R or the stop (whichever first), for nopen
    i = MJ.searchsorted(e['te']) + 1; tp = e['px'] + e['v'] * 2 * e['R']
    for k in range(i, min(len(MJ), i + 30 * 96)):
        if (L[k] <= e['sl'] if e['v'] > 0 else H[k] >= e['sl']): return int(MJ[k])
        if (H[k] >= tp if e['v'] > 0 else L[k] <= tp): return int(MJ[k])
    return int(MJ[min(len(MJ) - 1, i + 30 * 96)])
E.sort(key=lambda e: (e['te'], e['t0']));
CUT1 = lambda e: (e['ma'].get('x') and not e['ma'].get('ok')) or (e['ma'].get('x') and e['ma'].get('ok') and (e['lab'].get('H1', {}).get('own') or {}).get('ph') == '推進' and e['lab']['H1']['own']['n'] >= 7)   # 12/29 1 段目（あなたが決めた）: H1 20・75 クロス済みで 75 が逆か平ら、または クロス済み・75 が向きで H1 7 波以上（表の旧「推進 6 以上」）
seen = collections.Counter(); OPEN = []
for e in E:
    k = (e['te'], e['v']); seen[k] += 1; e['dup'] = seen[k]
    e['nopen'] = sum(1 for v, te, tu in OPEN if v == e['v'] and te < e['te'] < tu)
    e['tend'] = until(e); OPEN.append((e['v'], e['te'], e['tend']))
    e['f'] = F.get(f"{e['t0']},{e['v']}", {}); e['ma'] = MA.get(f"{e['te']},{e['v']}", {}); lb = LB.get(k); e['lab'] = lb[0]['lab'] if lb else {}
    e['yr'] = datetime.datetime.fromtimestamp(e['te'] * 60, datetime.UTC).year
json.dump(E, open(f'{R}/all.json', 'w'), ensure_ascii=False)
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100 * p)}%（{len(g)}）{3 * p - 1:+.2f} 偶{round(100 * r2(a)) if a else '—'}・奇{round(100 * r2(b)) if b else '—'}"
def bins(x, cuts, labs):
    if x is None: return '—'
    for c, l in zip(cuts, labs):
        if x < c: return l
    return labs[-1]
wvn = lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= 6 else ('7波以上' if s['n'] % 2 else '8波以上')   # 12/29 user: 「波は 1 波、2 波、3 波、4 波で書いてほしい」 (n is the wave number: odd = push, even = pullback)
wv = lambda tf: (lambda e: wvn(e['lab'].get(tf, {}).get('own')))
def area(e):
    d, h, o = e['lab'].get('D1', {}).get('own'), e['lab'].get('H4', {}).get('own'), e['lab'].get('H4', {}).get('opp')
    return ('H4 が自分の向き' + ('・日足も' if d else '・日足は数えなし')) if h else ('H4 は反対だけ' if o else 'H4 は数えなし')
CUTS = [('線の種類（触れた線）', lambda e: ['TL と水平線' if 'TL' in e['hk'] and any('TL' not in z for z in e['hk'].split('・')) else 'TL' if 'TL' in e['hk'] else '水平線']),
        ('根拠（触れた線）', lambda e: e['hk'].split('・')), ('形', lambda e: ['ダブル' if 'ダブル' in e['trig'] else 'ダウ転換']),
        ('同じ入り足で何件目', lambda e: [str(e['dup']) if e['dup'] < 3 else '3 以上']), ('前の入りがまだ持っている数', lambda e: [str(e['nopen']) if e['nopen'] < 3 else '3 以上']),
        ('エリア（D1・H4 の数え）', lambda e: [area(e)]),
        ('波 W1', lambda e: [wv('W1')(e)]), ('波 D1', lambda e: [wv('D1')(e)]), ('波 H4', lambda e: [wv('H4')(e)]), ('波 H1', lambda e: [wv('H1')(e)]),
        ('H1 の 20・75', lambda e: ['—' if not e['ma'] else 'クロス済み・75 が向きに傾く' if e['ma'].get('ok') else 'クロス済み・75 は逆か平ら' if e['ma'].get('x') else 'クロス前']),
        ('H1 の押しの回数', lambda e: [bins(e['ma'].get('pba'), (1, 2, 3, 4), ('クロス前', '1 回目', '2 回目', '3 回目', '4 回目以上'))]),
        ('損切り幅（ATR4）', lambda e: [bins(e['Ra4'], (0.8, 1.3, 2), ('0.8 未満', '0.8〜1.3', '1.3〜2', '2 以上'))]),
        ('触れてから入るまで', lambda e: [bins(e['f'].get('tw'), (1, 4, 12), ('1 時間未満', '1〜4 時間', '4〜12 時間', '12 時間以上'))]),
        ('出入口・ネックの大きさ（ATR4）', lambda e: [bins(e['f'].get('pr'), (0.8, 1.2, 2), ('0.5〜0.8', '0.8〜1.2', '1.2〜2', '2 以上'))]),
        ('直前 24 時間に線を割っていたか', lambda e: [bins(e['f'].get('pre24'), (-0.3, 0.3, 1), ('離れていた', '線の近く', '0.3〜1 割っていた', '1 超え'))]),
        ('触れてから線を割った深さ', lambda e: [bins(e['f'].get('brk'), (0, 0.3, 0.6), ('割らない', '0〜0.3', '0.3〜0.6', '0.6 以上'))]),
        ('直前 2 時間の一番速い動き', lambda e: [bins(e['f'].get('fast2'), (1, 2, 3), ('1 未満', '1〜2', '2〜3', '3 以上'))]),
        ('触れる前 12 時間のまっすぐ度', lambda e: [bins(e['f'].get('er12'), (0.1, 0.3, 0.5), ('0.1 未満', '0.1〜0.3', '0.3〜0.5', '0.5 以上'))]),
        ('触れる前 12 時間の M15 ダウの点', lambda e: [bins(e['f'].get('pts_in'), (3, 5, 8), ('0〜2', '3〜4', '5〜7', '8 以上'))]),
        ('触れてから入るまでの M15 ダウの点', lambda e: [bins(e['f'].get('pts_out'), (1, 2, 4), ('0', '1', '2〜3', '4 以上'))])]
out = [f'# {W}：全部の入り（{len(E)} 件、入り足と向きの種類 {len({(e["te"], e["v"]) for e in E})}）', '', 'セル：2R（件数）1 回あたり 偶・奇。', '', f'全体：{cell(E)}', f'同じ入り足の 1 件目だけ：{cell([e for e in E if e["dup"] == 1])}', f'前の入りを持っていない時だけ：{cell([e for e in E if e["nopen"] == 0])}']
for t, f in CUTS:
    G = collections.defaultdict(list)
    for e in E:
        for k in f(e): G[k].append(e)
    out += ['', f'## {t}', '', '| | 全部 | 同じ入り足の 1 件目だけ |', '|---|---|---|'] + [f'| {k} | {cell(g)} | {cell([e for e in g if e["dup"] == 1])} |' for k, g in sorted(G.items(), key=lambda x: -len(x[1]))]
open(f'{R}/tables.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[:8]))
