"""1/2 あなた「絞りすぎ。H1 の波は 1〜3 と 4 波以降くらいの広い集団で。根拠は水平線の種類ごと、TL の時間足ごと、両方入っているものは何と何の組み合わせか」:
土台（4,981 件）の根拠を、重なっていた入り（同じ足・同じ向き）の根拠を全部合わせて（kinds を合わせる）、1 つだけの根拠は種類ごと、2 つ以上は組み合わせごとに。
列：全体・H1 の 1〜3 波・H1 の 4 波以降。スプ込み 2R、1 回あたり R、前半〜2014 / 後半 2015〜。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4base.py')
B, s3, r, yr, n, ev = G['B'], G['s3'], G['r'], G['yr'], G['n'], G['ev']
U = collections.defaultdict(set)
for e in s3: U[(e['_s'], e['te'], e['v'])].update(e['kinds'])
ka = lambda e: sorted(U[(e['_s'], e['te'], e['v'])])
ORD = ['前の高値', '砦', '2回止まった', '出入口', 'ダブルボトムのネック', '推進TL H1', '推進TL H4', '推進TL D1']
name = lambda e: '＋'.join(sorted(ka(e), key=ORD.index))
BOX = [('全体', lambda e: True), ('H1 の 1〜3 波', lambda e: n(e) in (1, 2, 3)), ('H1 の 4 波以降', lambda e: n(e) is not None and n(e) >= 4)]
def cell(L):
    if len(L) < 30: return f"（{len(L)} 件・{round(r(L))}%）" if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    q = lambda X: f"{round(r(X))}" if len(X) >= 30 else '—'
    return f"{round(r(L))}%・{ev(L):+.2f}R（{len(L)}）前{q(h)}・後{q(k)}"
C = collections.Counter(name(e) for e in B)
hz = lambda e: [k for k in ka(e) if not k.startswith('推進TL')]; tl = lambda e: [k for k in ka(e) if k.startswith('推進TL')]
out = ['# 土台：根拠の種類・組み合わせ（11 通貨、重なりは 1 件で根拠は全部合わせた、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。30 件未満は（件数・2R）。', '',
       '## 大きな分け', '', '| 根拠 | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
for t, g in (('水平線だけ', lambda e: hz(e) and not tl(e)), ('TL だけ', lambda e: tl(e) and not hz(e)), ('水平線と TL の両方', lambda e: hz(e) and tl(e)), ('水平線 2 つ以上（TL なし）', lambda e: len(hz(e)) >= 2 and not tl(e)), ('TL 2 つ以上（水平線なし）', lambda e: len(tl(e)) >= 2 and not hz(e))):
    out.append(f'| {t} | ' + ' | '.join(cell([e for e in B if bf(e) and g(e)]) for _, bf in BOX) + ' |')
out += ['', '## 根拠が 1 つだけ（種類ごと）', '', '| 根拠 | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
for k in ORD:
    out.append(f'| {k} | ' + ' | '.join(cell([e for e in B if bf(e) and name(e) == k]) for _, bf in BOX) + ' |')
out += ['', '## 根拠が 2 つ以上（組み合わせごと、全体で多い順）', '', '| 組み合わせ | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
for k, c in C.most_common():
    if '＋' in k: out.append(f'| {k} | ' + ' | '.join(cell([e for e in B if bf(e) and name(e) == k]) for _, bf in BOX) + ' |')
open('results/rep4kind_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
