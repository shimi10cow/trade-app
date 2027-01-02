"""1/2 V3（4 回目のチャート）。決め方（今までの答え 19 件で 13 件合う、消したい 4 件は全部当たる）：
H1 の押しの中に 4 時間で 2 ATR4 以上の急落。その安値から入りまでに、次のどれかがあれば残す：
  H1 の安値の切り上げ（1.9 × H1 ATR7 のジグザグ＝波の数えの H1 ダウ）、H1 のダウ、
  M15 のダウの点の安値（入りと同じ 0.3 ATR4 のジグザグ）が、その時の線から ±0.3 ATR4（入りの『触れた』と同じ幅）に 3 点以上（入りの底も 1 点）。
どれもない → 切る。切る 6・残す 4、前に出した入りは除く、7 通貨。チャートに、数えた安値を短い線で描く。"""
import runpy, json, os, shutil, pickle, glob
import pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, ks, h4n, dn, n = G['L'], G['ks'], G['h4n'], G['dn'], G['n']
O = pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3e.pkl', 'rb'))
key = lambda e: (e['_s'], e['te'], e['v'])
shown = set()
for f in glob.glob('results/sel_dm_20270102*.json'):
    for s, S in json.load(open(f)).items():
        for k in S: te, v = k.split(','); shown.add((s, int(te), int(v)))
def pts(o):
    a4 = o['a4']; pb = o['v'] * o['pb']; P = list(o.get('LW', {}).get('s3', [])) + [(o['tb'], pb, o['v'] * o['lb'])]
    return [(t, p) for t, p, l in P if abs(p - l) <= 0.3 * a4]
E = {key(e): e for e in L}
C = []
for k, o in O.items():
    if k in shown or k not in E: continue
    P = pts(o); h1 = o['hl'] or o['dow']; cut = not (h1 or len(P) >= 3 or len(o['h1p']) >= 3)
    C.append((cut, E[k], o, P, h1))
print('候補', len(C), '切る', sum(c[0] for c in C))
def pick(X, m):
    X.sort(key=lambda x: x[1]['te']); return [X[round(i * (len(X) - 1) / max(1, m - 1))] for i in range(m)] if len(X) >= m else X
S = pick([c for c in C if c[0]], 12) + pick([c for c in C if not c[0]], 8)
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_v3_5.json'): shutil.copy(p, 'results/sel_dm_20270102_before_v3_5.json')
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']; o2 = {s: {} for s in PG}
for cut, e, o, P, h1 in S:
    v = e['v']
    xl = [dict(k='hz', lab='押しの始まり（H1 のトレンドの始まり）', tf='H1', ta=o['st'], pa=o['stp'], tb=e['te'], pb=o['stp'], t0=o['st'], br=0)]
    xl += [dict(k='hz', lab=f'H1 の点 {i + 1}', tf='H1', ta=t - 180, pa=float(pp), tb=t + 180, pb=float(pp), t0=t - 180, br=0) for i, (t, pp) in enumerate(o['h1p'])]
    xl += [dict(k='hz', lab='急落の安値' if v > 0 else '急騰の高値', tf='H1', ta=o['clt'], pa=o['clp'], tb=e['te'], pb=o['clp'], t0=o['clt'], br=0)]
    xl += [dict(k='hz', lab=f'数えた{"安値" if v > 0 else "高値"} {i + 1}', tf='M15', ta=t - 90, pa=float(v * pp), tb=t + 90, pb=float(v * pp), t0=t - 90, br=0) for i, (t, pp) in enumerate(P)]
    info = f"{o['ctime']} までの 4 時間で {o['dr']:.1f} ATR4 の急{'落' if v > 0 else '騰'}。その後 入りまでに、H1 の{'安値の切り上げ' if v > 0 else '高値の切り下げ'}（H1 のダウの数え）{'あり' if h1 else 'なし'}、線の近く（±0.3 ATR4）の M15 のダウの{'安値' if v > 0 else '高値'} {len(P)} 点、H1 の点 {len(o['h1p'])} 点。押しの始まり {str(pd.Timestamp(o['st'] * 60, unit='s'))[:16]}"
    o2[e['_s']][f"{e['te']},{e['v']}"] = dict(score=0, item='V3', xl=xl, look=f"V3（5 回目）：{info}。この決め方だと「{'切る' if cut else '残す'}」。合っているか。",
        parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']], kinds='・'.join(sorted(ks(e))),
        res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
json.dump(o2, open(p, 'w'), ensure_ascii=False, indent=1); print('選んだ', len(S), '切る', sum(c[0] for c in S))
