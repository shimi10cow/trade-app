"""1/2 あなた「根拠別に。根拠と日足の波・H4 の波が分かる形で。水平線だけなら何の種類か、調整 TL だけならそれだけ、組み合わせがあるなら組み合わせで」:
決めた切りの後（rep4grid の K）。根拠＝同じ足・同じ向きの重なりを合わせた触れた線の種類（kinds の和）。調整 TL＝H1 のエントリー前の調整 TL が引けていて割れた（l3.brok）を「調整TL」として足す。
表 1：根拠の組み合わせ × H4 押し 4・2・6 波・まとめ（まとめ 30 件以上）。表 2〜4：H4 の波ごとに、根拠の組み合わせ × 日足の塊。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
with contextlib.redirect_stdout(io.StringIO()): A = runpy.run_path('wavecls/rep4allw.py')
K, h4n, c, COL = G['K'], G['h4n'], G['c'], G['COL']
U = collections.defaultdict(set)
for e in A['ALL']: U[(e['_s'], e['te'], e['v'])].update(e['kinds'])
SH = {'推進TL H1': 'TL H1', '推進TL H4': 'TL H4', '推進TL D1': 'TL D1', 'ダブルボトムのネック': 'ネック'}
ORD = ['TL D1', 'TL H4', 'TL H1', '砦', '前の高値', '出入口', '2回止まった', 'ネック', '調整TL']
def combo(e):
    s = {SH.get(k, k) for k in U[(e['_s'], e['te'], e['v'])]}
    if (e.get('l3') or {}).get('brok'): s.add('調整TL')
    return '＋'.join(k for k in ORD if k in s) or '（なし）'
WS = ['押し 4波', '押し 2波', '押し 6波']; L0 = [e for e in K if h4n(e) in WS]
cnt = collections.Counter(combo(e) for e in L0)
out = ['# 根拠の組み合わせ（決めた切りの後、11 通貨、1/2）', '', '調整TL＝H1 のエントリー前の調整 TL が引けていて割れた。ネック＝ダブルボトム（トップ）のネック。セル＝スプ込み 2R（件数）前半/後半。', '',
       '## 1. 根拠の組み合わせ × H4 の波（まとめ 30 件以上、多い順）', '', '| 根拠 | H4 押し 4 波 | H4 押し 2 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|']
rows = [k for k, v in cnt.most_common() if v >= 30]
for k in rows: out.append(f'| {k} | ' + ' | '.join(c([e for e in L0 if h4n(e) == w and combo(e) == k]) for w in WS) + f" | {c([e for e in L0 if combo(e) == k])} |")
out.append(f"| ほか（30 件未満の組み合わせ） | " + ' | '.join(c([e for e in L0 if h4n(e) == w and combo(e) not in rows]) for w in WS) + f" | {c([e for e in L0 if combo(e) not in rows])} |")
# 要素ごと（その根拠を含む）
out += ['', '## 2. 根拠の要素を含むか（含む入り全部、組み合わせ込み）', '', '| 含む根拠 | H4 押し 4 波 | H4 押し 2 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|']
for k in ORD:
    f = lambda e, k=k: k in combo(e).split('＋')
    out.append(f'| {k} | ' + ' | '.join(c([e for e in L0 if h4n(e) == w and f(e)]) for w in WS) + f" | {c([e for e in L0 if f(e)])} |")
for w in WS:
    L = [e for e in L0 if h4n(e) == w]; cw = collections.Counter(combo(e) for e in L)
    out += ['', f'## H4 {w}：根拠の組み合わせ × 日足の塊（この波で 30 件以上）', '', '| 根拠 | ' + ' | '.join(t for t, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
    for k in [k for k, v in cw.most_common() if v >= 30]:
        out.append(f'| {k} | ' + ' | '.join(c([e for e in L if combo(e) == k and cf(e)]) for _, cf in COL) + ' |')
open('results/rep4basis_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
