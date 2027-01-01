# 1/1 tlwave: あなた「4 波以降の点だけで作った H1 の TL はあまり効かない気がする。今の数えで見てほしい。大規模じゃなく直近分かる所だけでいい（どうせ数え直す）」
#  → 2021 年以降・dup==1・H4 自分の向き 4・6 波・H1 MA クロス済み・根拠（触れた時＋後で届いた）に H1 TL がある入り。入りの時点の H1 の印（vnow.snapshot、今の数え）で、
#  TL の 2 点がどの波の点か（印の時刻と 1 時間以内なら その番号、そうでなければ「a〜b の間」）を付ける。出力 results/<dir>/tlwave.json。使い方：python3 tlwave.py AUDJPY
import os, sys, json, time
SYM = sys.argv[1]; os.environ['SYM'] = SYM
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
D = {'EURUSD': 'eu21c', 'EURJPY': 'ej21', 'CADJPY': 'cj21', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'USDCHF': 'uf21'}[SYM]
R = os.path.join(HERE, '..', 'results', D); A = json.load(open(f'{R}/all.json')); GL = json.load(open(f'{R}/grlate.json'))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
import pandas as pd
E = [e for e in A if e['dup'] == 1 and own(e, 'H4') in (4, 6) and e['ma'].get('x') and pd.Timestamp(e['te'] * 60, unit='s').year >= 2021]
def tl(e): return [x for x in (e.get('gx') or []) + GL.get(f"{e['te']},{e['v']}", []) if 'p1' in x and x['k'].endswith('H1')]
E = [e for e in E if tl(e)]
def lab(W, t):
    for m in W:
        if abs(m['t'] - t) <= 60: return m['txt']
    b = [m for m in W if m['t'] < t]; a = [m for m in W if m['t'] > t]
    return f"{b[-1]['txt'] if b else '前'}〜{a[0]['txt'] if a else '今'}の間"
out = {}; t0 = time.time()
for e in E:
    te = e['te']; now = te if pagetime.usdst(te) else te - 60
    M = [m for m in vnow.snapshot(now)['H1'] if m['vw'] == e['v'] and m['t'] <= te]
    o = [i for i, m in enumerate(M) if m['txt'] == '起点']
    W = [dict(t=m['t'], txt=m['txt'], p=m['p']) for m in (M[o[-1]:] if o else M) if m['txt'] == '起点' or m['txt'][:1].isdigit()]
    out[f"{te},{e['v']}"] = dict(w=W, tl=[dict(t1=x['t1'], t2=x['t2'], a=lab(W, x['t1']), b=lab(W, x['t2'])) for x in tl(e)])
json.dump(out, open(f'{R}/tlwave.json', 'w'), ensure_ascii=False); print(SYM, len(out), f'{time.time() - t0:.0f}s')
