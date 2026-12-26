# 12/26: the wide population (place + M15 trigger, 1354) — environment (wave position) × 根拠 × each standard filter. Stop only.
import json, os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, '..', 'results', os.environ.get('WNAME', 'wide'), 'labels.json'))); yr = lambda t: pd.Timestamp(t * 60, unit='s').year
h = lambda e, tf: (e['lab'][tf]['own'] or {}).get('n')
def cells(X):
    if not X: return '0 | | | |'
    r = lambda Y: f"{sum(e['mfe'] >= 2 for e in Y) / len(Y):.0%}" if Y else '—'
    ev = [e for e in X if yr(e['te']) % 2 == 0]; od = [e for e in X if yr(e['te']) % 2]
    return f"{len(X)}{'' if len(X) >= 30 else '（参考）'} | {sum(e['mfe'] >= 1 for e in X) / len(X):.0%} | {r(X)} | {r(ev)}（{len(ev)}） | {r(od)}（{len(od)}）"
H = "| 件数 | 1R | 2R | 2R 偶数年 | 2R 奇数年 |"
h1g = lambda e: '1時間なし' if h(e, 'H1') is None else '1時間 1・2波の中' if h(e, 'H1') <= 2 else '1時間 3波以上の中'
h4g = lambda e: '4H なし' if h(e, 'H4') is None else '4H 押しの中（2・4・6…）' if h(e, 'H4') % 2 == 0 else '4H 推進の中（1・3・5…）'
print(f"広い母集団 {len(L)} 件：{cells(L)}\n標準の条件も通る {sum(e['std'] for e in L)} 件：{cells([e for e in L if e['std']])}\nでたらめの目安 1R 50%・2R 33%")
print(f"\n### 4H × 1時間\n| 4H | 1時間 {H}\n|---|---|---|---|---|---|---|")
for a in ('4H 押しの中（2・4・6…）', '4H 推進の中（1・3・5…）', '4H なし'):
    for b in ('1時間 1・2波の中', '1時間 3波以上の中', '1時間なし'):
        print(f"| {a} | {b} | {cells([e for e in L if h4g(e) == a and h1g(e) == b])} |")
print(f"\n### 4H の n波の中\n| 4H {H}\n|---|---|---|---|---|---|")
for n in range(1, 10):
    X = [e for e in L if h(e, 'H4') == n or (n == 9 and (h(e, 'H4') or 0) >= 9) or (n == 8 and (h(e, 'H4') or 0) >= 8 and h(e, 'H4') % 2 == 0)]
    if n >= 8: X = [e for e in L if (h(e, 'H4') or 0) >= 8 and (h(e, 'H4') % 2 == 0) == (n == 8)]
    print(f"| {n}波{'以上' if n >= 8 else ''}の中 | {cells(X)} |")
KIND = ['砦', '前の高値', '出入口', '2回止まった', '推進TL H4', '推進TL D1', '推進TL H1']
print(f"\n### 根拠（触れた線、重なりあり）× 1時間\n| 根拠 | 1時間 {H}\n|---|---|---|---|---|---|---|")
for k in KIND:
    for b in ('1時間 1・2波の中', '1時間 3波以上の中'):
        print(f"| {k} | {b} | {cells([e for e in L if k in e['line'].split('・') and h1g(e) == b])} |")
NM = dict(BR='伸び切りは調整TL 待ち（BR）', H1S='1時間の推進TL は 4H の初めだけ（H1S）', FX3='初め以外は水平線が必要（FX=3）', RUNW='起点から 9 ATR 以上は入らない（RUNW）', RUNMAX='押しの底から 3.5 ATR 以上は入らない（RUNMAX）',
          IMPX='強い押しのダブルボトムは取らない（IMPX）', CTR='逆の H4 が 5 ATR 以上進んだら入らない（CTR）', OPP='すぐ先に逆の推進TL（OPP）', LH='ネックは切り下げた高値だけ（LH）')
print(f"\n### 根拠の組（水平線だけ／推進TL だけ／両方）× 1時間\n| 根拠 | 1時間 {H}\n|---|---|---|---|---|---|---|")
def grp(e):
    P = e['line'].split('・'); tl = any('推進TL' in p for p in P); hz = any('推進TL' not in p for p in P)
    return '水平線＋推進TL' if tl and hz else '推進TL だけ' if tl else '水平線だけ'
for k in ('水平線だけ', '推進TL だけ', '水平線＋推進TL'):
    for b in ('1時間 1・2波の中', '1時間 3波以上の中'):
        print(f"| {k} | {b} | {cells([e for e in L if grp(e) == k and h1g(e) == b])} |")
print(f"\n### 標準の絞り：落ちる物と残る物\n| 絞り | 落ちる／残る | 1時間 {H}\n|---|---|---|---|---|---|---|---|")
for f, nm in NM.items():
    for b in ('全部', '1時間 1・2波の中', '1時間 3波以上の中'):
        Y = L if b == '全部' else [e for e in L if h1g(e) == b]
        print(f"| {nm} | 落ちる | {b} | {cells([e for e in Y if f in e['drop']])} |")
        print(f"| {nm} | 残る | {b} | {cells([e for e in Y if f not in e['drop']])} |")
