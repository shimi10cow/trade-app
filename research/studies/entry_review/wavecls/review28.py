# 12/31 review28: あなた「（MA の間は）やめよう。件数は残しつつ明らかに悪い所を削りたい。てか、なんで AUDUSD そんな弱い？」→ results/eu21c/review28.md（読むだけ）。
#  全部の入り（外す 1 番の後）と枝（H4 4波・6波 × 押し 2 回目以上）で、AUDUSD と他の通貨を比べる：同じ年（2010〜）だけで、年ごと、届いた所（1R・1.5R・2R・3R）、損切りの幅、買い・売り。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0])
n4 = lambda e: own(e, 'H4').get('n') or 0
BR = [e for e in AL if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]
import statistics as st
R2 = lambda g, r=2: f"{100*sum(x['mfe']>=r for x in g)/len(g):.0f}%" if g else '—'
o = ['# なぜ AUDUSD が弱いか（9 通貨、外す 1 番の後）', '']
for title, S in (('全部の入り', AL), ('枝：H4 4波・6波 × 押し 2 回目以上', BR)):
    o += [f'## {title}（2010 年以降だけ＝AUDUSD のデータがある年にそろえる）', '', '| 通貨 | 件数 | 1R | 1.5R | 2R | 3R | 損切りの幅（ATR4、中央） | 買いの 2R | 売りの 2R | 年あたり件数 |', '|---|---|---|---|---|---|---|---|---|---|']
    for nm, _ in P:
        g = [e for e in S if e['_s'] == nm and e['yr'] >= 2010]
        if not g: continue
        yrs = len({e['yr'] for e in g})
        o.append(f"| {nm} | {len(g)} | {R2(g,1)} | {R2(g,1.5)} | {R2(g)} | {R2(g,3)} | {st.median(e.get('Ra4') or e.get('a4') or 0 for e in g):.2f} | {R2([e for e in g if e['v']>0])} | {R2([e for e in g if e['v']<0])} | {len(g)/yrs:.0f} |")
    o.append('')
o += ['## 全部の入りの年ごとの 2R（2010 年以降）', '', '| 年 | AUDUSD | 他の 8 通貨 | 差 |', '|---|---|---|---|']
for y in range(2010, 2027):
    a = [e for e in AL if e['_s'] == 'AUDUSD' and e['yr'] == y]; b = [e for e in AL if e['_s'] != 'AUDUSD' and e['yr'] == y]
    if a and b:
        pa = 100*sum(x['mfe']>=2 for x in a)/len(a); pb = 100*sum(x['mfe']>=2 for x in b)/len(b)
        o.append(f"| {y} | {pa:.0f}%（{len(a)}） | {pb:.0f}%（{len(b)}） | {pa-pb:+.0f} |")
o += ['', '## 全部の入りの見方ごと：AUDUSD と他の 8 通貨（2010 年以降）', '', '| 見方 | 分け方 | AUDUSD | 他の 8 通貨 |', '|---|---|---|---|']
R2n = lambda g: f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）" if g else '—'
for k in ('H4 の波', 'H4 の段階', '日足の波', '線の種類', '一番近い線', 'きっかけ', '日足 横ばい', '4H・1時間のダウ'):
    for v in sorted({e['_f'][k] for e in AL}):
        a = [e for e in AL if e['_s'] == 'AUDUSD' and e['yr'] >= 2010 and e['_f'][k] == v]; b = [e for e in AL if e['_s'] != 'AUDUSD' and e['yr'] >= 2010 and e['_f'][k] == v]
        if len(a) >= 30: o.append(f"| {k} | {v} | {R2n(a)} | {R2n(b)} |")
open(f'{ER}/results/eu21c/review28.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
