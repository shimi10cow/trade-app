"""1/2 あなた「14 番に当たるやつを上げてほしい。チャート確認する」「9 番も」: 今の条件（4,693 件）から、ページに出せる 7 通貨 × 各 2 件ずつ。
14＝入りの値段から 2〜3R 先に、入りと逆に傾く H4・日足の自動の線（割れていない、2 点目が入りの前）がある入り。その線を描く。
9＝H1 のエントリー前の調整 TL を ATR の 10 倍以上越えてからの入り（l3.x ≥ 10）。その調整 TL（2 点は H1 の足の高値・安値）を描く。
届いた・届かずは成績に近い割合（14：14 件中 5 件届いた、9：14 件中 4 件届いた）、年に散らす。→ results/sel_dm_20270102.json（前の中身は _before_re914.json）。"""
import json, runpy, io, contextlib, shutil, os, sys
import pandas as pd
sys.path.insert(0, 'wavecls')
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4re7.py')
import htlcut
L, h4n, n, dn, ks, l3 = G['L'], G['h4n'], G['n'], G['dn'], G['ks'], G['l3']
d3 = G['d3']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
def hline(e):
    v, te, px, R = e['v'], e['te'], e['px'], e['R']; best = None
    for tf in ('D1', 'H4'):
        for x in htlcut._lines(e['_s'])[tf]:
            if x[4] == x[2] or x[4] > te or v * (x[5] - x[3]) >= 0 or (x[7] and x[7] <= te): continue
            d = v * (x[3] + (x[5] - x[3]) * (te - x[2]) / (x[4] - x[2]) - px) / R
            if d >= -0.3 and (best is None or d < best[0]): best = (d, tf, x)
    return best
PK = {}
def h1px(s, t, hi):
    if s not in PK:
        d = pd.read_pickle(f'{SP}{s}_long_server.pkl'); PK[s] = d
    d = PK[s]; a = pd.Timestamp(t * 60, unit='s'); w = d.loc[a:a + pd.Timedelta(minutes=59)]
    return float(w.h.max() if hi else w.l.min())
W14 = {'EURUSD', 'GBPUSD', 'GBPJPY', 'CADJPY', 'AUDUSD'}; W9 = {'AUDUSD', 'EURJPY', 'AUDJPY', 'CADJPY'}
out = {s: {} for s in PG}
def pick(X, i):
    X = sorted(X, key=lambda e: e['te']); return X[(i * 5 + 2) % len(X)] if X else None
for i, s in enumerate(PG):
    for item, f, WIN in (('14', lambda e: d3(e) is not None and 2 <= d3(e) < 3, W14), ('9', lambda e: (l3(e).get('x') or 0) >= 10, W9)):
        X = [e for e in L if e['_s'] == s and f(e)]
        for j, win in enumerate((True, False) if s in WIN else (False, False)):
            Y = [e for e in X if bool(e['okc']) == win and f"{e['te']},{e['v']}" not in out[s]] or [e for e in X if f"{e['te']},{e['v']}" not in out[s]]
            e = pick(Y, i + j)
            if not e: print('なし', s, item); continue
            if item == '14':
                d, tf, x = hline(e); xl = [dict(k='old', lab=f'逆向きの {tf} の線（{d:.1f}R 先）', tf=tf, ta=x[2], pa=x[3], tb=x[4], pb=x[5], t0=x[2], br=0)]
                look = f'14 番：入りの値段から {d:.1f}R 先に、入りと逆に傾く {tf} の線がある（今は 2R まで切っていて、3R にするとこの入りも切られる）。あなたなら入る・入らないと、その理由。'
            else:
                q = l3(e); hi = e['v'] > 0
                p1, p2 = h1px(s, q['t1'], hi), h1px(s, q['t2'], hi)
                xl = [dict(k='old', lab=f"調整 TL（ATR の {q['x']:.0f} 倍越えて入った）", tf='H1', ta=q['t1'], pa=p1, tb=q['t2'], pb=p2, t0=q['t1'], br=0)]
                look = f"9 番：H1 のエントリー前の調整 TL を ATR の {q['x']:.0f} 倍越えてから入った（だいぶ前の線を見ている）。線は H1 の足の{'高値' if hi else '安値'}で引いた。あなたなら入る・入らないと、その理由。"
            out[s][f"{e['te']},{e['v']}"] = dict(score=0, item=item, xl=xl, look=look, parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']],
                                                 kinds='・'.join(sorted(ks(e))), res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
            print(s, item, len(X), e['okc'], pd.Timestamp(e['te'] * 60, unit='s'))
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_re914.json'): shutil.copy(p, 'results/sel_dm_20270102_before_re914.json')
json.dump(out, open(p, 'w'), ensure_ascii=False, indent=1)
