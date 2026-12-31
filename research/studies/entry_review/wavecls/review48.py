# 12/31 review48: あなた「（触れた後に届いた線も根拠に）入れて。それだけ修正して全部で結果また出して」「逆も（水平線に触れてから TL に触れる）しっかり見てほしい」
#  → results/eu21c/review48.md。根拠＝触れた時の線 ＋ 触れてから入るまでに届いた線（wavecls/grlate.py、results/<dir>/grlate.json）。
#  入りの件数・2R・A2 は変わらない。変わるのはカット 1（H1 の TL だけ × 開き 3 以上）とカット 2（水平線を H1 の終値で越えた。後で届いた線は届いた時から入るまで）。
#  FX 11 通貨。土台（H4 4・6 波）と枝（× H1 クロス済み × 押し 2 回目以上）。前（触れた時の線だけ）と後を並べる。
import sys, os, json, copy, collections, numpy as np, pandas as pd; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
src = open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21'), ('CHFJPY', 'cf21')]")
src = src.replace("P = [(nm, [e for e in E if not G3_(e)]) for nm, E in P]; AL = [e for _, E in P for e in E]", "")
exec(src)
sys.path.insert(0, SP); from rvlib import server_to_jst_min
DIRS = {'ユーロドル': 'eu21c', 'AUDUSD': 'au21c', 'EURJPY': 'ej21', 'USDJPY': 'uj21', 'CADJPY': 'cj21', 'USDCAD': 'uc21', 'AUDJPY': 'aj21', 'GBPUSD': 'gu21', 'GBPJPY': 'gj21', 'USDCHF': 'uf21', 'CHFJPY': 'cf21'}
SYMS = {'ユーロドル': 'EURUSD'}
NOW6 = ('AUDJPY', 'GBPJPY', 'ユーロドル', 'CADJPY', 'EURJPY', 'USDCHF')
n4 = lambda e: own(e, 'H4').get('n') or 0
X2 = {(s, te, v): r for s, te, v, r, *_ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
X2h = {(s, te, v): h for s, te, v, r, h, _ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
L2 = [e for e in AL if n4(e) in (4, 6)]
GL = {nm: json.load(open(f'{ER}/results/{d}/grlate.json')) for nm, d in DIRS.items()}
st = collections.Counter(); kinds_add = collections.Counter()
for e in L2:
    e['r2'] = X2.get((e['_s'], e['te'], e['v'])); e['_hk0'] = e['hk']; e['_gx0'] = list(e.get('gx') or [])
    add = GL[e['_s']].get(f"{e['te']},{e['v']}") or []
    for a in add: a.setdefault('at', e['t0'])
    ks = e['hk'].split('・'); new = [a['k'] for a in add if a['k'] not in ks]
    e['_hk1'] = '・'.join(ks + sorted(set(new), key=new.index)); e['_gx1'] = e['_gx0'] + add
    if add: st['足した入り'] += 1; st['触れた後に届いた'] += any(a['at'] > e['t0'] for a in add)
    for a in add: kinds_add['TL' if 'p1' in a else '水平線'] += 1
# H1 close break per horizontal (window: from its touch to entry)
for nm in DIRS:
    sym = SYMS.get(nm, nm); m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); Xb = m.resample('1h').agg({'c': 'last'}).dropna()
    J = np.asarray(server_to_jst_min(pd.DatetimeIndex(Xb.index)) + 60); C = Xb.c.values
    for e in L2:
        if e['_s'] != nm: continue
        for tag in ('0', '1'):
            nb = 0
            for g in e['_gx' + tag]:
                if 'p1' in g or 'p' not in g: continue
                a = J.searchsorted(max(e['t0'], g.get('at', e['t0'])), 'right'); b = J.searchsorted(e['te'], 'right')
                if b > a: nb = max(nb, int((-e['v'] * (C[a:b] - g['p']) > 0).sum()))
            e['_n' + tag] = nb
def h1only(hk):
    ks = hk.split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    return len(tl) == len(ks) and {k.split()[-1] for k in tl} == {'H1'}
cut1 = lambda e, t: h1only(e['_hk' + t]) and (e['hs'].get('gap') or 0) >= 3
keep = lambda e, t: not cut1(e, t) and e['_n' + t] == 0
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
def a2(g):
    g = [e for e in g if e['r2'] is not None]
    if not g: return '—'
    ex = sorted(g, key=lambda e: e['te'] + X2h[(e['_s'], e['te'], e['v'])]); eq = np.cumsum([e['r2'] for e in ex]); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    return f"{sum(e['r2'] for e in g):+.0f}R・{np.mean([e['r2'] for e in g]):+.2f}・DD {dd:.0f}R"
o = ['# 根拠に「触れてから入るまでに届いた線」を足した後（FX 11 通貨）', '',
     f"土台（H4 4・6 波）{len(L2)} 件のうち、根拠が増えた入り {st['足した入り']} 件（触れた後に届いた線があるのは {st['触れた後に届いた']} 件）。足した線：水平線 {kinds_add['水平線']}・TL {kinds_add['TL']}。", '',
     '前＝今までの根拠（触れた時の線だけ）。後＝足した後。カット 1・2 は前と同じ決まりで、根拠だけ変える。A2 は 10 通貨分（AUDUSD なし）。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨', lambda e: True), ('捨てた 5 通貨', lambda e: e['_s'] not in NOW6)):
    for sn, base in (('土台', lambda e: True), ('枝', lambda e: e['ma'].get('x') and e['pbn'] >= 2)):
        G = [e for e in L2 if f(e) and base(e)]
        o += [f'## {lab}・{sn}', '', '| | カット 1 で外れる | カット 2 で外れる | 残り | 残りの 2R | 前半・後半 | 残りの A2（合計・1 件・DD） |', '|---|---|---|---|---|---|---|']
        for t, tn in (('0', '前'), ('1', '後')):
            k = [e for e in G if keep(e, t)]
            o.append(f"| {tn} | {sum(cut1(e, t) for e in G)} | {sum(not cut1(e, t) and e['_n' + t] > 0 for e in G)} | {len(k)} | {p2(k):.0f}% | {p2([e for e in k if e['yr'] <= 2014]):.0f}%・{p2([e for e in k if e['yr'] > 2014]):.0f}% | {a2(k)} |")
        a = [e for e in G if keep(e, '0') and not keep(e, '1')]; b = [e for e in G if keep(e, '1') and not keep(e, '0')]
        o.append(f"| 前は残り・後で外れる | {len(a)} 件・2R {p2(a):.0f}% | | | | | {a2(a)} |"); o.append(f"| 前は外れ・後で残る | {len(b)} 件・2R {p2(b):.0f}% | | | | | {a2(b)} |"); o.append('')
# cut 2 again, with the new grounds: entries with a horizontal ground (after)
o += ['## カット 2 の見直し：水平線を H1 の終値で越えたか（後の根拠、残り＝カット 1 の後）', '', '| 範囲 | 越えていない 2R（件数） | 越えた 2R（件数） | 差 |', '|---|---|---|---|']
for lab, f in (('今の 6 通貨・土台', lambda e: e['_s'] in NOW6), ('今の 6 通貨・枝', lambda e: e['_s'] in NOW6 and e['ma'].get('x') and e['pbn'] >= 2), ('FX 11 通貨・土台', lambda e: True), ('FX 11 通貨・枝', lambda e: e['ma'].get('x') and e['pbn'] >= 2)):
    G = [e for e in L2 if f(e) and not cut1(e, '1') and any('p1' not in g and 'p' in g for g in e['_gx1'])]
    x = [e for e in G if e['_n1'] == 0]; y = [e for e in G if e['_n1'] > 0]
    o.append(f"| {lab} | {p2(x):.0f}%（{len(x)}） | {p2(y):.0f}%（{len(y)}） | {p2(x) - p2(y):+.0f} |")
open(f'{ER}/results/eu21c/review48.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
