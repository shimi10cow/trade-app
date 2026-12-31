# 12/31 review16: あなた「1 外してデータはどうなった？」→ results/eu21c/review16.md（読むだけ）。9 通貨・全部の入りから、外す 1 番（H1 の TL だけ × 開き 3 以上）を外した前後を、全体・通貨ごと・前半後半で。◎ も。
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review11.py').read().split("hit = scan()")[0])
G3 = lambda e: lt(e) == 'TL だけ（H1）' and (e['hs'].get('gap') or 0) >= 3
KEEP = [e for e in AL if not G3(e)]
R2 = lambda g: f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%" if g else '—'
row = lambda g: f"{len(g)} | {R2(g)} | {tr(g)/len(g):+.2f} | {tr(g):+d}R"
o = ['# 外す 1 番（H1 の TL だけ × 開き 3 以上）を外した前後（9 通貨、全部の入り）', '', '「1 件あたり R」「合計」は 2R で +2、届かなければ −1 の目安。', '',
     '| | 件数 | 2R | 1 件あたり R | 合計 |', '|---|---|---|---|---|', f'| 外す前 | {row(AL)} |', f'| 外した後 | {row(KEEP)} |', f'| 外れた入り | {row([e for e in AL if G3(e)])} |', '',
     '## 通貨ごと', '', '| 通貨 | 外す前（件数・2R・1 件あたり R） | 外した後 | 外れた件数 |', '|---|---|---|---|']
for nm, _ in P:
    a = [e for e in AL if e['_s'] == nm]; b = [e for e in KEEP if e['_s'] == nm]
    o.append(f"| {nm} | {len(a)}・{R2(a)}・{tr(a)/len(a):+.2f} | {len(b)}・{R2(b)}・{tr(b)/len(b):+.2f} | {len(a)-len(b)} |")
o += ['', '## 前半・後半', '', '| 時期 | 外す前 | 外した後 |', '|---|---|---|']
for nm, f in (('前半（〜2014）', lambda e: e['yr'] <= 2014), ('後半（2015〜）', lambda e: e['yr'] > 2014)):
    a = [e for e in AL if f(e)]; b = [e for e in KEEP if f(e)]
    o.append(f"| {nm} | {len(a)}・{R2(a)}・{tr(a)/len(a):+.2f} | {len(b)}・{R2(b)}・{tr(b)/len(b):+.2f} |")
dm = lambda e: (own(e, 'H4').get('n') or 0) >= 4 and e['ew4'].get('b1') is False and e['ew4'].get('r31') is not None and e['ew4']['r31'] < 1.34
a = [e for e in AL if dm(e)]; b = [e for e in KEEP if dm(e)]
o += ['', '## ◎（H4 4波以降・1波を割っていない・伸び率 1.34 未満）', '', '| | 件数 | 2R | 1 件あたり R | 合計 |', '|---|---|---|---|---|', f'| 外す前 | {row(a)} |', f'| 外した後 | {row(b)} |']
open(f'{ER}/results/eu21c/review16.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
