"""1/2 あなた「H4 の 4 波に絞る。分けたいのは H1 の波の数、MA から見た H1 の押しのタイミング、根拠（水平線・TL・両方）」: 11 通貨の H4 押し 4 波の入りを分ける。
スプ込み 2R、前半（〜2014）・後半、全体より良い通貨の数。MA は h1ma.json（H1 の 20・75）：x＝20 が 75 の入りの側、pba＝クロスから何回目の押し、pos＝入りの値段と 20・75。読むだけ。"""
import json, collections, datetime, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep11.py')
ALL, h4n, P = G['ALL'], G['h4n'], G['P']
MA = {}
for s, w, c, ho in P:
    for k, q in json.load(open(f'results/{w}/h1ma.json')).items(): MA[(s, k)] = q
yr = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC).year
L4 = [e for e in ALL if h4n(e) == '押し 4波']
S = [p[0] for p in P]
r = lambda L: 100 * sum(e['okc'] for e in L) / len(L) if L else None
base = r(L4)
f = lambda L: f"{round(r(L))}%" if len(L) >= 30 else '—'
out = [f'# H4 押し 4 波を分ける（11 通貨、1/2）', '', f'H4 押し 4 波：{len(L4)} 件・スプ込み 2R {round(base)}%。30 件未満は —。「良い通貨」＝その通貨の押し 4 波全体より 3 ポイント以上良い通貨の数（30 件以上の通貨のうち）。', '']
def tab(title, g, rows):
    D = collections.defaultdict(list)
    for e in L4:
        k = g(e)
        if k is not None: D[k].append(e)
    out.extend([f'## {title}', '', '| 分け | 入り | スプ込み 2R | 前半〜2014 | 後半 2015〜 | 良い通貨 / 悪い通貨 |', '|---|---|---|---|---|---|'])
    for k in rows:
        L = D.get(k, [])
        if not L: continue
        up = dn = 0
        for s in S:
            X = [e for e in L if e['_s'] == s]; B = [e for e in L4 if e['_s'] == s]
            if len(X) >= 30:
                d = r(X) - r(B); up += d >= 3; dn += d <= -3
        out.append(f"| {k} | {len(L)} | {f(L)} | {f([e for e in L if yr(e['te']) <= 2014])} | {f([e for e in L if yr(e['te']) > 2014])} | {up} / {dn} |")
    out.append('')
def h1w(e):
    o = ((e.get('lab') or {}).get('H1') or {}).get('own')
    return None if not o else (f"{o['ph']} {o['n']}波" if o['n'] < 7 else f"{o['ph']} 7波以上")
tab('H1 の波（入りの向きの数え）', h1w, [f'押し {n}波' for n in (2, 4, 6)] + ['押し 7波以上'] + [f'推進 {n}波' for n in (1, 3, 5)] + ['推進 7波以上'])
def ma(e): return MA.get((e['_s'], f"{e['te']},{e['v']}"))
def pba(e):
    q = ma(e)
    if not q: return None
    if not q['x']: return 'MA が逆（H1 の 20 が 75 の逆側）'
    n = q.get('pba')
    return None if n is None else (f'クロスから {n} 回目の押し' if n < 4 else 'クロスから 4 回目以上の押し')
tab('MA から見た H1 の押しのタイミング（H1 の 20 が 75 の入りの側の時、クロスから何回目の押しか）', pba, [f'クロスから {n} 回目の押し' for n in (1, 2, 3)] + ['クロスから 4 回目以上の押し', 'MA が逆（H1 の 20 が 75 の逆側）'])
def pos(e):
    q = ma(e); return None if not q else q['pos']
tab('入りの値段と H1 の 20・75 の位置', pos, ['両方より上', '間', '両方より下'])
def gk(e):
    K = set('TL' if k.startswith(('推進TL', '調整TL')) else '水平線' for k in e.get('kinds') or [])
    return None if not K else ('両方' if len(K) == 2 else ('水平線だけ' if K == {'水平線'} else 'TL だけ'))
tab('根拠（水平線・TL・両方）', gk, ['水平線だけ', 'TL だけ', '両方'])
open('results/rep4w_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
