# 12/30 TL の格上げの効き方（tlup.json の付け直し、読むだけ）と、組 M・N の答えとの合い方
import json, collections, numpy as np, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; R = f'{ER}/results/full20'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep1.json'))}; H = json.load(open(f'{R}/h1state.json')); U = json.load(open(f'{R}/tlup.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
for e in E: e['hs'] = H.get(f"{e['te']},{e['v']}", {}); e['hk2'] = U[f"{e['t0']},{e['te']},{e['v']}"]
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
TLk = lambda s: s.startswith('推進TL')
def kind(hk):
    ks = hk.split('・'); t = [k for k in ks if TLk(k)]; h = [k for k in ks if not TLk(k)]
    return ('TL だけ（' + '・'.join(sorted({k.split()[-1] for k in t})) + '）') if t and not h else '両方' if t else '水平線だけ'
GAP = 2.66; gw = lambda e: (e['hs'].get('gap') or 0) >= GAP
out = ['# TL の格上げ（H1 → H4、H4 → 日足）の効き方', '', '決め方：2 点とも上の足のダウの点で、上の足が高値更新（売りは安値更新）した後なら上の足の線（wavecls/tlup.py）。1 段目を通った入り 1578 件。', '',
       '## 名前が変わった入り', '', '| 前 → 後 | 件数・2R |', '|---|---|']
ch = collections.defaultdict(list)
for e in E:
    if e['hk'] != e['hk2']: ch[f"{e['hk']} → {e['hk2']}"].append(e)
for k, g in sorted(ch.items(), key=lambda x: -len(x[1])): out.append(f'| {k} | {cell(g)} |')
out += ['', '## 触れた線の種類（前と後）', '', '| 線の種類 | 前 | 後 |', '|---|---|---|']
for k in sorted({kind(e['hk']) for e in E} | {kind(e['hk2']) for e in E}):
    out.append(f"| {k} | {cell([e for e in E if kind(e['hk']) == k])} | {cell([e for e in E if kind(e['hk2']) == k])} |")
cut1 = lambda e: kind(e['hk']) == 'TL だけ（H1）' and gw(e); cut2 = lambda e: kind(e['hk2']) == 'TL だけ（H1）' and gw(e)
out += ['', '## 決めた 2 段目（H1 の TL だけ × 開きが広い を外す）', '', '| | 外す | 残り |', '|---|---|---|',
        f'| 前の名前で | {cell([e for e in E if cut1(e)])} | {cell([e for e in E if not cut1(e)])} |', f'| 格上げ後の名前で | {cell([e for e in E if cut2(e)])} | {cell([e for e in E if not cut2(e)])} |']
up = [e for e in E if kind(e['hk']) == 'TL だけ（H1）' and kind(e['hk2']) != 'TL だけ（H1）']
out += ['', f'## H1 の TL だけ だったのが H4 の線になった入り（{len(up)} 件）', '', f'全体：{cell(up)}　開きが広い：{cell([e for e in up if gw(e)])}　MA の間：{cell([e for e in up if e["ma"].get("pos") == "間"])}',
        f"残った H1 の TL だけ：{cell([e for e in E if kind(e['hk2']) == 'TL だけ（H1）'])}　うち MA の間：{cell([e for e in E if kind(e['hk2']) == 'TL だけ（H1）' and e['ma'].get('pos') == '間'])}"]
# 組 M・N の答え
AN = {}
for l in open(f'{ER}/db/whynot_20261230a.jsonl'):
    x = json.loads(l); n = x['data'].get('note', '')
    if ('-H43M' in x['id'] or '-H43N' in x['id']) and n.startswith('【'): AN[x['id']] = n[1:n.index('】')]
out += ['', '## 組 M・N の答えと格上げ', '', '| 組・答え | 格上げした | しない |', '|---|---|---|']
it = {x['id']: x for x in json.load(open(f'{ER}/results/chk_tl2_20261229.json'))}
key = {pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M'): e for e in E}
C = collections.Counter()
for i, a in AN.items():
    e = key.get(i.split('-', 2)[2]); 
    if not e: continue
    g = i.split('-')[1][-1]; aa = 'いる・完璧' if a in ('いる', '完璧') else a; C[(g, aa, kind(e['hk2']) != 'TL だけ（H1）')] += 1
for g in 'MN':
    for aa in ('いる・完璧', 'いらない', '迷う'): out.append(f'| {g} {aa} | {C[(g, aa, True)]} | {C[(g, aa, False)]} |')
open(f'{R}/tlup.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
