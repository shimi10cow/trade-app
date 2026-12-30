# 12/30 review9: あなた「マス見直して、そこでも傾向を見れるかもしれへん。USD ドルストはダウがいい、水平線がいい、MA 効いてるのが強い、みたいな」「OK。表をつけて、その方向性で作成していって」
#  → results/gj21/review9.md（読むだけ、回し直しなし）。9 通貨・2 段目の後 keep2a・2R で決める（3R は参考）。
#  ① 全部のマスを 9 通貨で見直す：その通貨の全体との差を、たまたまの幅で割った「たまたま度」z で並べる。
#     z＝（そのマスで 2R に届いた数 − その通貨の全体の率なら届くはずの数）を 9 通貨で足して、たまたまの散らばり（√Σ n·p·(1−p)）で割る。|z| が 2 以上ならたまたまでは 20 回に 1 回くらいしか出ない差。
#  ② ◎（H4 4波以降・1波を割っていない・伸び率 1.34 未満）の中を、線・調整TL・MA などで分ける（比べる相手は各通貨の◎の率）。
#  ③ ドルストレート（ユーロドル・AUDUSD・USDJPY・USDCAD・ポンドドル）とクロス円（EURJPY・CADJPY・AUDJPY・ポンド円）で分ける。
import json, math, sys
sys.argv = ['x']; ER = '/home/user/trade-app/research/studies/entry_review'
src = open(f'{ER}/wavecls/cmp9.py').read().split("W6 = [")[0]; exec(src)   # 読み込みとマスの定義は cmp9 と同じ
W6 = ['1波', '2波', '3波', '4波', '5波以上', '数えなし']; PBK = ['クロス前', '押し 1 回目', '押し 2 回目', '押し 3 回目以上']
USD = ('ユーロドル', 'AUDUSD', 'USDJPY', 'USDCAD', 'GBPUSD'); JPX = ('EURJPY', 'CADJPY', 'AUDJPY', 'GBPJPY')
MARU = lambda e: wv(e, 'H4') in ('4波', '5波以上') and b1(e) is False and r31(e) is not None and r31(e) < R31
ctb = lambda e: 'H4 の調整TL が抜けて入った' if e.get('ctbH4') else 'H1 の調整TL が抜けて入った' if e.get('ctbH1') else '調整TL なし（引けていない）'
def bins(x, cuts, names):
    if x is None: return '—'
    for c, n in zip(cuts, names):
        if x < c: return n
    return names[-1]
ldb = lambda e: bins(e.get('ldx'), (1, 2, 3), ('線から 1 未満', '線から 1〜2', '線から 2〜3', '線から 3 以上'))
d75 = lambda e: bins(e['hs'].get('d75'), (0.5, 1, 2), ('75 から 0.5 未満', '75 から 0.5〜1', '75 から 1〜2', '75 から 2 以上'))
mapos = lambda e: e['ma'].get('pos') or '—'
FAM = [('日足の波', [(w, lambda e, w=w: wv(e, 'D1') == w) for w in W6]),
       ('H4 の波', [(w, lambda e, w=w: wv(e, 'H4') == w) for w in W6]),
       ('H1 の波', [(w, lambda e, w=w: wv(e, 'H1') == w) for w in W6]),
       ('押しの回数', [(p, lambda e, p=p: pb(e) == p) for p in PBK]),
       ('H4 の波 × 押し', [(f'H4 {w} × {p}', lambda e, w=w, p=p: wv(e, 'H4') == w and pb(e) == p) for w in W6[:5] for p in PBK]),
       ('H1 の波 × 押し', [(f'H1 {w} × {p}', lambda e, w=w, p=p: wv(e, 'H1') == w and pb(e) == p) for w in W6[:5] for p in PBK]),
       ('日足の波 × H4 の波', [(f'日足 {a} × H4 {b}', lambda e, a=a, b=b: wv(e, 'D1') == a and wv(e, 'H4') == b) for a in W6[:5] for b in W6[:5]]),
       ('4波以降の形', [('H4 4波以降 × 1波を割った', lambda e: wv(e, 'H4') in ('4波', '5波以上') and b1(e) is True),
                     ('H4 4波以降 × 割っていない × 伸び率 1.34 以上', lambda e: wv(e, 'H4') in ('4波', '5波以上') and b1(e) is False and r31(e) is not None and r31(e) >= R31),
                     ('◎ H4 4波以降 × 割っていない × 伸び率 1.34 未満', MARU)]),
       ('4H・1時間のダウ', [(f'4H {a}・1時間 {b}', lambda e, a=a, b=b: dw(e['h4']) == a and dw(e['h1']) == b) for a in ('自分の向き', '逆向き') for b in ('自分の向き', '逆向き')]),
       ('線の種類', [(k, lambda e, k=k: lt(e) == k) for k in ('TL だけ（H1）', 'TL だけ（H4・日足）', '水平線だけ', '水平線と TL')]),
       ('調整TL', [(k, lambda e, k=k: ctb(e) == k) for k in ('H4 の調整TL が抜けて入った', 'H1 の調整TL が抜けて入った', '調整TL なし（引けていない）')]),
       ('線からの離れ（ATR4）', [(k, lambda e, k=k: ldb(e) == k) for k in ('線から 1 未満', '線から 1〜2', '線から 2〜3', '線から 3 以上')]),
       ('H1 の MA との位置', [(k, lambda e, k=k: mapos(e) == k) for k in sorted({mapos(e) for _, E in P3 for e in E})]),
       ('20 と 75 の開き', [(k, lambda e, k=k: gap(e) == k) for k in ('狭い（1 未満）', '中（1〜2）', '広い（2 以上）')]),
       ('75 からの離れ（ATR）', [(k, lambda e, k=k: d75(e) == k) for k in ('75 から 0.5 未満', '75 から 0.5〜1', '75 から 1〜2', '75 から 2 以上')]),
       ('H1 3波で高値更新だけ', [('H1 高値更新だけ', lambda e: e['rc']['newhi']), ('H1 高値更新なし', lambda e: not e['rc']['newhi'])])]
def stat(f, base=None, pairs=None):
    """9 通貨（または pairs）を合わせた：件数・2R・3R・その通貨の基準との差・z・上だった通貨数"""
    n = h = h3 = exp = var = 0; up = cnt = 0
    for nm, E in P3:
        if pairs and nm not in pairs: continue
        B = [e for e in E if base(e)] if base else E
        if not B: continue
        p = r2(B); g = [e for e in B if f(e)]
        if not g: continue
        k = sum(x['mfe'] >= 2 for x in g); n += len(g); h += k; h3 += sum(x['mfe'] >= 3 for x in g); exp += len(g) * p; var += len(g) * p * (1 - p)
        if len(g) >= 10: cnt += 1; up += (k / len(g) > p)
    if not n: return None
    return dict(n=n, r2=h / n, r3=h3 / n, d=(h - exp) / n, z=(h - exp) / math.sqrt(var) if var else 0, up=up, cnt=cnt)
fmt = lambda s: f"{100*s['r2']:.0f}% | {100*s['r3']:.0f}% | {s['n']} | {100*s['d']:+.0f} | {s['z']:+.1f} | {s['up']}/{s['cnt']}"
H = '| マス | 2R | 3R | 件数 | 各通貨の全体との差 | たまたま度 z | 全体より上だった通貨 |'; HL = '|---|---|---|---|---|---|---|'
o = ['# マスの見直し（9 通貨、2 段目の後 keep2a）', '',
     '読み方：「各通貨の全体との差」＝そのマスの 2R の率が、各通貨の全体（全部の入り）よりどれだけ高いか（9 通貨の平均、ポイント）。「たまたま度 z」＝差がたまたまでどれくらい出にくいか。±2 を超えたら、たまたまではまず出ない（20 回に 1 回以下）。±3 を超えたらほぼ確か。「全体より上だった通貨」＝10 件以上ある通貨のうち、その通貨の全体より 2R の率が高かった数。', '',
     '全体（2R）：' + '　'.join(f'{nm} {100*r2(E):.0f}%（{len(E)}）' for nm, E in P3), '']
rows = []
for fam, cs in FAM:
    for nm, f in cs:
        s = stat(f)
        if s and s['n'] >= 60: rows.append((fam, nm, s))
o += ['## ① 強いマス（たまたま度 z が +2 以上、件数 60 以上、z の大きい順）', '', '| 種類 | ' + H[2:], '|---|' + HL[1:]]
o += [f'| {fam} | {nm} | {fmt(s)} |' for fam, nm, s in sorted(rows, key=lambda r: -r[2]['z']) if s['z'] >= 2]
o += ['', '## ① 弱いマス（z が −2 以下、z の小さい順）', '', '| 種類 | ' + H[2:], '|---|' + HL[1:]]
o += [f'| {fam} | {nm} | {fmt(s)} |' for fam, nm, s in sorted(rows, key=lambda r: r[2]['z']) if s['z'] <= -2]
o += ['', '## ① 種類ごとの全部（参考）', '']
for fam, cs in FAM:
    o += [f'### {fam}', '', H, HL]
    for nm, f in cs:
        s = stat(f)
        if s: o.append(f'| {nm} | {fmt(s)} |')
    o.append('')
# ② ◎の中
sm = stat(MARU)
o += ['## ② ◎の中を分ける', '', f"◎全体：2R {100*sm['r2']:.0f}%・3R {100*sm['r3']:.0f}%（{sm['n']} 件、各通貨の全体より {100*sm['d']:+.0f} ポイント、z {sm['z']:+.1f}、上だった通貨 {sm['up']}/{sm['cnt']}）。", '',
      'ここの「差」と z は、**各通貨の◎の率**と比べたもの（◎の中でさらに上か下か）。「上だった通貨」は、◎の中で 10 件以上ある通貨のうち、その通貨の◎より高かった数。', '']
IN = ['線の種類', '調整TL', '線からの離れ（ATR4）', 'H1 の MA との位置', '20 と 75 の開き', '75 からの離れ（ATR）', '押しの回数', '日足の波', 'H1 の波', '4H・1時間のダウ', 'H1 3波で高値更新だけ']
for fam, cs in FAM:
    if fam not in IN: continue
    o += [f'### ◎ × {fam}', '', H, HL]
    for nm, f in cs:
        s = stat(f, base=MARU)
        if s: o.append(f'| {nm} | {fmt(s)} |')
    o.append('')
# ③ ドルスト・クロス円
def grp(f, base=None):
    a, b = stat(f, base, USD), stat(f, base, JPX)
    if not a or not b: return None
    za = (a['d'] - b['d']) / math.sqrt((a['r2'] * (1 - a['r2'])) / a['n'] + (b['r2'] * (1 - b['r2'])) / b['n'])
    return a, b, za
GH = '| マス | ドルスト 2R | 件数 | 差 | クロス円 2R | 件数 | 差 | 2 つの違いのたまたま度 |'; GL = '|---|---|---|---|---|---|---|---|'
g2 = lambda nm, r: f"| {nm} | {100*r[0]['r2']:.0f}% | {r[0]['n']} | {100*r[0]['d']:+.0f} | {100*r[1]['r2']:.0f}% | {r[1]['n']} | {100*r[1]['d']:+.0f} | {r[2]:+.1f} |"
o += ['## ③ ドルストレートとクロス円', '', 'ドルスト＝ユーロドル・AUDUSD・USDJPY・USDCAD・ポンドドル。クロス円＝EURJPY・CADJPY・AUDJPY・ポンド円。「差」はその組の中の各通貨の全体との差。最後の列は、ドルストとクロス円の差がたまたまでどれくらい出にくいか（±2 超えで違いあり）。', '']
o += ['全体：ドルスト ' + f"{100*sum(r2(E)*len(E) for nm, E in P3 if nm in USD)/sum(len(E) for nm, E in P3 if nm in USD):.0f}%" + '　クロス円 ' + f"{100*sum(r2(E)*len(E) for nm, E in P3 if nm in JPX)/sum(len(E) for nm, E in P3 if nm in JPX):.0f}%", '']
BIG = []
for fam, cs in FAM:
    for nm, f in cs:
        r = grp(f)
        if r and r[0]['n'] >= 40 and r[1]['n'] >= 40: BIG.append((fam, nm, r))
o += ['### 2 つの組で違いが大きいマス（たまたま度 ±2 以上、どちらも 40 件以上）', '', '| 種類 ' + GH, '|---' + GL]
o += [f'| {fam} ' + g2(nm, r) for fam, nm, r in sorted(BIG, key=lambda x: -abs(x[2][2])) if abs(r[2]) >= 2]
o += ['', '### ◎の中：ドルスト・クロス円', '', GH, GL]
r = grp(lambda e: True, base=MARU)
a, b = stat(MARU, None, USD), stat(MARU, None, JPX); o.append(f"| ◎（各組の全体と比べた） | {100*a['r2']:.0f}% | {a['n']} | {100*a['d']:+.0f} | {100*b['r2']:.0f}% | {b['n']} | {100*b['d']:+.0f} | — |")
for fam, cs in FAM:
    if fam not in ('線の種類', '調整TL', 'H1 の MA との位置', '4H・1時間のダウ', '線からの離れ（ATR4）'): continue
    for nm, f in cs:
        r = grp(f, base=MARU)
        if r: o.append(g2(f'◎ × {nm}', r))
o.append('')
open(f'{ER}/results/gj21/review9.md', 'w').write('\n'.join(o) + '\n')
print('\n'.join(x for x in o if not x.startswith('|') or 'たまたま' in x or True)[:200])
