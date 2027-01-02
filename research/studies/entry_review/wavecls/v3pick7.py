"""1/2 V3（6 回目のチャート）。決め方：急落（v3sel6 と同じ）の安値から入りの底までに、1 ATR4 以上戻していた、または急落の後に M15 の転換（wide.json の入り）がもう出ていた → 残す。
どちらでもない（急落の後の最初の転換）→ 切る。あなた「気になるところを 20 件ぐらい」：戻した幅 0.6〜1.5 ATR4 の微妙な所から、切る 12・残す 8。前に出した入りは除く。7 通貨。"""
import runpy, json, os, shutil, pickle, glob, collections
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, ks, h4n, dn, n = G['L'], G['ks'], G['h4n'], G['dn'], G['n']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'; PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
W = {'EURUSD': 'eu22', 'AUDUSD': 'au22', 'GBPUSD': 'gu22', 'EURJPY': 'ej22', 'GBPJPY': 'gj22', 'AUDJPY': 'aj22', 'CADJPY': 'cj22'}
O = pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3e.pkl', 'rb'))
key = lambda e: (e['_s'], e['te'], e['v']); tm = lambda ix: np.asarray((ix - pd.Timestamp(0)) // pd.Timedelta('1min'), dtype=np.int64)
shown = set()
for f in glob.glob('results/sel_dm_20270102*.json'):
    for s, S in json.load(open(f)).items():
        for k in S: te, v = k.split(','); shown.add((s, int(te), int(v)))
C = []
for s in PG:
    BY = collections.defaultdict(list)
    for x in json.load(open(f'results/{W[s]}/wide.json')): BY[x['v']].append(x['te'])
    M = pd.read_pickle(f'{SP}{s}_long_server.pkl').resample('15min').agg({'h': 'max', 'l': 'min'}).dropna()
    for e in [e for e in L if e['_s'] == s and key(e) in O]:
        o = O[key(e)]; nk = e['nk']; v = e['v']; col = M.h.values if v > 0 else M.l.values; idx = None
        for of in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - of; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; break
        if idx is None: continue
        H = M.h.values if v > 0 else -M.l.values
        icl = idx.searchsorted(pd.Timestamp(o['clt'] * 60, unit='s')); ib = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'))
        if ib > icl + 1: kk = icl + int(np.argmax(H[icl:ib])); up = (H[kk] - v * o['clp']) / e['a4']; tk = int(tm(idx[kk:kk + 1])[0]); pk = float(v * H[kk])
        else: up, tk, pk = 0.0, None, None
        prev = sorted({t for t in BY[v] if o['clt'] < t < e['te'] - 30})
        cut = up < 1.0 and not prev
        C.append(dict(cut=cut, e=e, o=o, up=up, tk=tk, pk=pk, prev=prev))
print('候補', len(C), '切る', sum(c['cut'] for c in C))
pool = [c for c in C if key(c['e']) not in shown and 0.6 <= c['up'] <= 1.5]
def pick(X, m):
    X.sort(key=lambda c: c['e']['te']); return [X[round(i * (len(X) - 1) / max(1, m - 1))] for i in range(m)] if len(X) >= m else X
S = pick([c for c in pool if c['cut']], 12) + pick([c for c in pool if not c['cut']], 8)
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_v3_6.json'): shutil.copy(p, 'results/sel_dm_20270102_before_v3_6.json')
o2 = {s: {} for s in PG}
for c in S:
    e, o = c['e'], c['o']; v = e['v']
    xl = [dict(k='hz', lab='押しの始まり', tf='H1', ta=o['st'], pa=o['stp'], tb=e['te'], pb=o['stp'], t0=o['st'], br=0),
          dict(k='hz', lab='急落の安値' if v > 0 else '急騰の高値', tf='H1', ta=o['clt'], pa=o['clp'], tb=e['te'], pb=o['clp'], t0=o['clt'], br=0)]
    if c['tk']: xl.append(dict(k='hz', lab=f"戻した所（{c['up']:.1f} ATR4）", tf='M15', ta=c['tk'] - 120, pa=c['pk'], tb=c['tk'] + 240, pb=c['pk'], t0=c['tk'] - 120, br=0))
    info = (f"{o['ctime']} までの 4 時間で {o['dr']:.1f} ATR4 の急{'落' if v > 0 else '騰'}。その後 入りの底までに {c['up']:.1f} ATR4 戻した。"
            f"急落の後の M15 の転換：{('あり（' + '・'.join(str(pd.Timestamp(t * 60, unit='s'))[5:16] for t in c['prev'][:3]) + '）') if c['prev'] else 'なし（この入りが最初）'}")
    o2[e['_s']][f"{e['te']},{e['v']}"] = dict(score=0, item='V3', xl=xl, look=f"V3（6 回目）：{info}。この決め方だと「{'切る' if c['cut'] else '残す'}」。合っているか。",
        parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']], kinds='・'.join(sorted(ks(e))),
        res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
json.dump(o2, open(p, 'w'), ensure_ascii=False, indent=1); print('選んだ', len(S), '切る', sum(c['cut'] for c in S))
