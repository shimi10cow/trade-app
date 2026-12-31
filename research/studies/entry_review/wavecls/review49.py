# 12/31 review49: あなた「水平線と TL 両方の根拠で入ってるやつの成績を出して。TL は時間足別に（H1・H4・日足）」→ results/eu21c/review49.md（読むだけ）。
#  根拠＝review48 の「後」（触れた後に届いた線も入れた根拠）、カット 1・2 の後。
import sys
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review48.py').read().split("o = ['# 根拠に")[0]
exec(src)
def comp(e):
    tf = sorted({g['k'].split()[-1] for g in e['_gx1'] if 'p1' in g}, key=['H1', 'H4', 'D1'].index); hz = any('p1' not in g and 'p' in g for g in e['_gx1'])
    t = '・'.join({'D1': '日足'}.get(x, x) for x in tf)
    return ('両方', '水平線 ＋ TL ' + t) if hz and tf else ('TL だけ', 'TL ' + t) if tf else ('水平線だけ', '水平線だけ')
def ar(g):
    x = [e['r2'] for e in g if e['r2'] is not None]; return f"{np.mean(x):+.2f}（{sum(x):+.0f}R）" if x else '—'
o = ['# 根拠の組み合わせ別の成績（触れた後に届いた線も入れた根拠、カット 1・2 の後）', '', 'A2 は枝だけ（10 通貨分）。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨', lambda e: True)):
    for sn, base in (('土台', lambda e: True), ('枝', lambda e: e['ma'].get('x') and e['pbn'] >= 2)):
        G = [e for e in L2 if f(e) and base(e) and keep(e, '1')]
        o += [f'## {lab}・{sn}（{len(G)} 件・2R {p2(G):.0f}%）', '', '| 大きな分け | 根拠 | 件数 | 2R | 前半・後半 | A2 1 件（合計） |', '|---|---|---|---|---|---|']
        grp = collections.defaultdict(list)
        for e in G: grp[comp(e)].append(e)
        for big in ('両方', 'TL だけ', '水平線だけ'):
            a = [e for k, g in grp.items() if k[0] == big for e in g]
            o.append(f"| **{big}** | 合計 | {len(a)} | {p2(a):.0f}% | {p2([e for e in a if e['yr'] <= 2014]):.0f}%・{p2([e for e in a if e['yr'] > 2014]):.0f}% | {ar(a) if sn == '枝' else '—'} |")
            for k, g in sorted(((k, g) for k, g in grp.items() if k[0] == big), key=lambda x: -len(x[1])):
                if big == '水平線だけ': continue
                o.append(f"| | {k[1]} | {len(g)} | {p2(g):.0f}% | {p2([e for e in g if e['yr'] <= 2014]):.0f}%・{p2([e for e in g if e['yr'] > 2014]):.0f}% | {ar(g) if sn == '枝' else '—'} |")
        o.append('')
open(f'{ER}/results/eu21c/review49.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
