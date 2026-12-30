# 12/30 review9b: あなた「◎の中での根拠ももうちょっと見直していいんじゃない？いっぱいあるでしょ。逆から見たときにどっちの波向いてるか（1時間で 5波以上で向かってきてるところを狙ってるのか）、根拠の水平線もトレンドラインもある」
#  → results/gj21/review9b.md（読むだけ）。◎の中を、逆向きの波の数え・自分の波の段階（推進か押しか）・根拠の線の内訳と数・きっかけ・段階で分ける。比べる相手は各通貨の◎の率（review9 の②と同じ）。
import json, math, collections
ER = '/home/user/trade-app/research/studies/entry_review'
_s = open(f'{ER}/wavecls/review9.py').read().split("\nprint(")[0].replace("open(f'{ER}/results/gj21/review9.md', 'w').write", "(lambda s: None)"); exec(_s)   # review9 の定義をそのまま使う（ファイルは書かない）
lab = lambda e, tf, s: (e['lab'].get(tf) or {}).get(s) or {}
def opn(e, tf):
    d = lab(e, tf, 'opp'); n = d.get('n')
    if not n: return '逆の数えなし'
    return f"逆 {n if n < 5 else '5以上'}波（{d.get('ph')}）"
def opn2(e, tf):
    n = lab(e, tf, 'opp').get('n')
    return '逆の数えなし' if not n else '逆 1〜2波' if n <= 2 else '逆 3〜4波' if n <= 4 else '逆 5波以上'
ph = lambda e, tf: lab(e, tf, 'own').get('ph') or '—'
K = lambda e: e.get('kinds') or []
HZ = ('前の高値', '前の安値')
def kz(e):
    ks = K(e); hz = [k for k in ks if not k.startswith('推進TL')]; tl = [k for k in ks if k.startswith('推進TL')]
    return hz, tl
nkind = lambda e: (lambda n: f'{n} 本' if n < 3 else '3 本以上')(len(K(e)))
CUT = [('逆向きの波（H1）', [(k, lambda e, k=k: opn2(e, 'H1') == k) for k in ('逆 1〜2波', '逆 3〜4波', '逆 5波以上', '逆の数えなし')]),
       ('逆向きの波（H1、細かく）', [(k, lambda e, k=k: opn(e, 'H1') == k) for k in sorted({opn(e, 'H1') for _, E in P3 for e in E if MARU(e)})]),
       ('逆向きの波（H4）', [(k, lambda e, k=k: opn2(e, 'H4') == k) for k in ('逆 1〜2波', '逆 3〜4波', '逆 5波以上', '逆の数えなし')]),
       ('逆向きの波（M15）', [(k, lambda e, k=k: opn2(e, 'M15') == k) for k in ('逆 1〜2波', '逆 3〜4波', '逆 5波以上', '逆の数えなし')]),
       ('自分の波の段階（H1）', [(k, lambda e, k=k: ph(e, 'H1') == k) for k in ('推進', '押し', '—')]),
       ('自分の波の段階（H4）', [(k, lambda e, k=k: ph(e, 'H4') == k) for k in ('推進', '押し', '—')]),
       ('根拠の線の数', [(k, lambda e, k=k: nkind(e) == k) for k in ('1 本', '2 本', '3 本以上')]),
       ('根拠の線の中身', [('水平線あり', lambda e: bool(kz(e)[0])), ('水平線なし', lambda e: not kz(e)[0]),
                     ('推進TL H1 あり', lambda e: '推進TL H1' in K(e)), ('推進TL H4 あり', lambda e: '推進TL H4' in K(e)), ('推進TL D1 あり', lambda e: '推進TL D1' in K(e)),
                     ('水平線と TL の両方', lambda e: bool(kz(e)[0]) and bool(kz(e)[1]))]),
       ('水平線の種類', [(k, lambda e, k=k: k in K(e)) for k in sorted({k for _, E in P3 for e in E if MARU(e) for k in K(e) if not k.startswith('推進TL')})]),
       ('一番近い線（gnear）', [(k, lambda e, k=k: e.get('gnear') == k) for k in sorted({str(e.get('gnear')) for _, E in P3 for e in E if MARU(e)})]),
       ('きっかけ（M15）', [(k, lambda e, k=k: e.get('trig') == k) for k in sorted({e.get('trig') for _, E in P3 for e in E if MARU(e)})]),
       ('段階（stage）', [(k, lambda e, k=k: e.get('stage') == k) for k in sorted({str(e.get('stage')) for _, E in P3 for e in E if MARU(e)})]),
       ('日足が横ばい', [('日足 横ばい', lambda e: e.get('d1flat') is True), ('日足 横ばいでない', lambda e: e.get('d1flat') is False)])]
o = ['# ◎の中の根拠を分ける（9 通貨、2 段目の後 keep2a）', '',
     f"◎全体：2R {100*sm['r2']:.0f}%・3R {100*sm['r3']:.0f}%（{sm['n']} 件）。下の「差」と「たまたま度 z」は、各通貨の◎の率と比べたもの（◎の中でさらに上か下か）。「上だった通貨」は、◎の中で 10 件以上ある通貨のうち、その通貨の◎より高かった数。", '',
     '注意：ここでも 70 くらいのマスを見ているので、z が ±2 を少し超えるマスはたまたまでも 1〜2 個出る。', '']
ALL = []
for fam, cs in CUT:
    o += [f'## {fam}', '', H, HL]
    for nm, f in cs:
        s = stat(f, base=MARU)
        if s: o.append(f'| {nm} | {fmt(s)} |'); ALL.append((fam, nm, s))
    o.append('')
o += ['## まとめ：◎の中で差が大きかった（|z| が 1.5 以上、20 件以上）', '', '| 種類 | ' + H[2:], '|---|' + HL[1:]]
o += [f'| {fam} | {nm} | {fmt(s)} |' for fam, nm, s in sorted(ALL, key=lambda r: -r[2]['z']) if abs(s['z']) >= 1.5 and s['n'] >= 20]
o += ['', '## ドルスト・クロス円（◎の中、差が大きいもの）', '', GH, GL]
for fam, cs in CUT:
    for nm, f in cs:
        r = grp(f, base=MARU)
        if r and abs(r[2]) >= 1.5 and r[0]['n'] >= 15 and r[1]['n'] >= 15: o.append(g2(f'{fam}：{nm}', r))
open(f'{ER}/results/gj21/review9b.md', 'w').write('\n'.join(o) + '\n')
