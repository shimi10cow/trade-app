# 1/1 a2rep: 全体・本線・枝の成績（A2）を前の数えと新しい数えで比べる。H4 の波の番号ごとの成績（本線の縛り方を見直すため）。→ results/eu21c/a2rep.md（読むだけ）
import json, numpy as np, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
DR = {'EURUSD': 'eu21c', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'CADJPY': 'cj21', 'EURJPY': 'ej21', 'USDCHF': 'uf21', 'AUDUSD': 'au21c', 'USDJPY': 'uj21', 'USDCAD': 'uc21', 'GBPUSD': 'gu21', 'CHFJPY': 'cf21'}
S6 = list(DR)[:6]; AL = []
for s, d in DR.items():
    R = f'{ER}/results/{d}'; A2 = json.load(open(f'{R}/a2_all.json')); X = json.load(open(f'{R}/htf_D1_H4_all.json')); PB = json.load(open(f'{R}/h1pbx3.json')); HS = json.load(open(f'{R}/h1state.json'))
    for e in json.load(open(f'{R}/all.json')):
        if e['dup'] != 1: continue
        k = f"{e['te']},{e['v']}"; x = X[k]; kp = f"{e['t0']},{e['te']},{e['v']}"
        ks = e['hk'].split('・'); tl = [q for q in ks if q.startswith('推進TL')]
        c1 = len(tl) == len(ks) and {q.split()[-1] for q in tl} == {'H1'} and ((HS.get(k) or {}).get('gap') or 0) >= 3
        AL.append(dict(s=s, te=e['te'], r=A2[k][0], mx=bool(e['ma'].get('x')), pbn=PB[kp]['pba2'] if kp in PB else (e['ma'].get('pba') or 0), c1=c1,
                       yr=pd.Timestamp(e['te'] * 60, unit='s').year, o={tf: (x['old'][tf] or {}).get('n') or 0 for tf in ('D1', 'H4', 'H1')}, n={tf: (x['new'][tf] or {}).get('n') or 0 for tf in ('D1', 'H4', 'H1')}))
def st(L):
    if not L: return None
    r = np.array([e['r'] for e in sorted(L, key=lambda e: e['te'])]); eq = np.cumsum(r); dd = float((np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max())
    a = [e['r'] for e in L if e['yr'] <= 2014]; b = [e['r'] for e in L if e['yr'] > 2014]
    return f"| {len(r)} | {r.sum():+.0f} | {r.mean():+.3f} | {100*(r>0).mean():.0f}% | {dd:.0f} | {np.mean(a) if a else 0:+.3f}・{np.mean(b) if b else 0:+.3f} |"
H = '| 件数 | 合計 R | 1 件あたり R | 勝ち | DD（R） | 前半・後半 |'
o = ['# 成績（A2＝+1.5R から H1 で追う）：前の数えと新しい数え', '', '新しい数え＝週足は前のまま、日足・H4・H1 は新しい決まり。DD＝時刻の順に全部のペアを足した時の一番大きい落ち込み。前半＝2014 年まで、後半＝2015 年から。カット 1（H1 の TL だけ × 開き 3 ATR 以上）を入れた行もある。カット 2・8 時間の決まりはまだ入っていない。', '']
for nm, L in (('11 ペア', AL), ('研究の 6 ペア', [e for e in AL if e['s'] in S6])):
    o += [f'## {nm}', '', '| 組 | 数え ' + H, '|---|---|---|---|---|---|---|---|']
    o.append('| 全体（全部の入り） | — ' + st(L))
    for w, lab in (('o', '前'), ('n', '新しい')):
        b = [e for e in L if e['mx'] and e[w]['H4'] in (4, 6)]
        o.append(f'| 本線（H1 MA クロス済み × H4 4・6 波） | {lab} ' + st(b))
        o.append(f'| 本線 × カット 1 | {lab} ' + st([e for e in b if not e['c1']]))
        o.append(f'| 枝（本線 × 押し 2 回目以上）× カット 1 | {lab} ' + st([e for e in b if not e['c1'] and e['pbn'] >= 2]))
    o += ['', f'### {nm}：H4 の波の番号ごと（新しい数え、H1 MA クロス済み、カット 1 の後）', '', '| H4 の波 ' + H, '|---|---|---|---|---|---|---|']
    for k in range(0, 13):
        g = [e for e in L if e['mx'] and not e['c1'] and e['n']['H4'] == k]
        if len(g) >= 20: o.append(f"| {'数えなし' if k == 0 else f'{k} 波'} " + st(g))
    o.append('| 14 波以上 ' + (st([e for e in L if e['mx'] and not e['c1'] and e['n']['H4'] >= 13]) or '| — |'))
    o += ['', f'### {nm}：同じく、MA クロス前も入れた H4 の波の番号ごと（新しい数え、カット 1 の後）', '', '| H4 の波 ' + H, '|---|---|---|---|---|---|---|']
    for k in range(0, 9):
        g = [e for e in L if not e['c1'] and e['n']['H4'] == k]
        if len(g) >= 20: o.append(f"| {'数えなし' if k == 0 else f'{k} 波'} " + st(g))
    o += ['', f'### {nm}：H4 の偶数の波（新しい数え、MA クロス済み、カット 1 の後）× 日足の波', '', '| H4 | 日足の波 ' + H, '|---|---|---|---|---|---|---|---|']
    for h4 in ((2,), (4,), (6,), (8, 10, 12)):
        for d in ((0,), (1, 2), (3,), (4, 5, 6), (7, 8, 9, 10, 11, 12, 13, 14, 15, 16)):
            g = [e for e in L if e['mx'] and not e['c1'] and e['n']['H4'] in h4 and e['n']['D1'] in d]
            if len(g) >= 20: o.append(f"| {'・'.join(map(str, h4))} 波 | {'数えなし' if d == (0,) else (str(d[0]) + '〜' + str(d[-1]) if len(d) > 1 else str(d[0])) + ' 波'} " + st(g))
    o.append('')
open(f'{ER}/results/eu21c/a2rep.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
