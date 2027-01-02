"""1/2 V3（7 回目）。あなた「急落（売りは急騰）は、根拠の線（TL・水平線）に触れた所から遡って見てほしい。線に触れる下落でなければ急落ではない」
「急落の後に H1 で高値ができてから転換して入っているなら残す」。買いで書く（売りは逆）。
急落：触れた時（t0）の前後 2 時間で一番安い H1 の安値（＝線に触れた下落の底）。そこで終わる 4 本の H1 で 2 ATR4 以上下げていたら急落。
残す（どれか）：a. 急落の安値から入りの底までに 1 ATR4 以上戻した。b. 急落の後に M15 の転換（wide.json の入り）がもう出ていた。
  c. 急落の安値の後、入りの底までに H1 の高値が確定した（H1 のダウの数え＝1.9 × H1 ATR7 のジグザグで、急落の安値の後に山ができた）。
どれもない → 切る。読むだけ。"""
import runpy, json, pickle, collections, sys
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L = G['L']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'; PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
W = {'EURUSD': 'eu22', 'AUDUSD': 'au22', 'GBPUSD': 'gu22', 'EURJPY': 'ej22', 'GBPJPY': 'gj22', 'AUDJPY': 'aj22', 'CADJPY': 'cj22'}
key = lambda e: (e['_s'], e['te'], e['v']); tm = lambda ix: np.asarray((ix - pd.Timestamp(0)) // pd.Timedelta('1min'), dtype=np.int64)
def zz(h, l, z):
    P = []; d = 0; eh, el = h[0], l[0]; hi_i = lo_i = 0
    for k in range(1, len(h)):
        zk = z[k]
        if d >= 0 and h[k] >= eh: eh, hi_i = h[k], k
        if d <= 0 and l[k] <= el: el, lo_i = l[k], k
        if d >= 0 and eh - l[k] >= zk and hi_i < k or (d == 0 and eh - l[k] >= zk): P.append((1, hi_i, eh)); d = -1; el, lo_i = l[k], k
        elif d <= 0 and h[k] - el >= zk and lo_i < k or (d == 0 and h[k] - el >= zk): P.append((-1, lo_i, el)); d = 1; eh, hi_i = h[k], k
    return P
OUT = {}
for s in PG:
    BY = collections.defaultdict(list)
    for x in json.load(open(f'results/{W[s]}/wide.json')): BY[x['v']].append(x['te'])
    raw = pd.read_pickle(f'{SP}{s}_long_server.pkl'); M = raw.resample('15min').agg({'h': 'max', 'l': 'min'}).dropna(); H1 = raw.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    trh = np.maximum(H1.h - H1.l, np.maximum(abs(H1.h - H1.c.shift()), abs(H1.l - H1.c.shift()))).fillna(H1.h - H1.l); AH = trh.ewm(alpha=1 / 7, adjust=False).mean().values
    for e in [e for e in L if e['_s'] == s]:
        nk = e.get('nk') or {}
        if nk.get('pn') is None or nk.get('pb') is None: continue
        v = e['v']; a4 = e['a4']; col = M.h.values if v > 0 else M.l.values; idx = None
        for of in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - of; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; off = of; break
        if idx is None: continue
        ixh = H1.index - off + pd.Timedelta('15min')
        hh = H1.h.values if v > 0 else -H1.l.values; ll = H1.l.values if v > 0 else -H1.h.values
        t0 = pd.Timestamp(e['t0'] * 60, unit='s')
        # 1/2 8 回目（あなた「急落は線に触れた所から遡って見る」）：押しの始まり（線に向かってきた H1 のトレンドの始まり、v3sel6 と同じ）から、触れた時までの中だけで急落を探す。
        jw = ixh.searchsorted(t0 - pd.Timedelta(days=30)); jt = ixh.searchsorted(t0)
        if jt - jw < 10: continue
        PW = zz(hh[jw:jt], ll[jw:jt], 1.9 * AH[jw:jt])[:-1]; hs_ = [p for p in PW if p[0] == 1]; ls2 = [p for p in PW if p[0] == -1]
        if not hs_: continue
        st_ = hs_[-1]; nh = hs_[-1][2]; nl = min([p[2] for p in ls2 if p[1] > hs_[-1][1]] or [ll[jw + hs_[-1][1]:jt].min()])
        for p in reversed(PW):
            if p[1] >= st_[1]: continue
            if p[0] == -1:
                if p[2] > nl: nl = p[2]
                else: break
            else:
                if p[2] > nh: nh = p[2]; st_ = p
                else: break
        j0 = jw + st_[1]
        if jt - j0 < 2: continue
        drs = [(hh[max(j0, k - 4):k + 1].max() - ll[k]) / a4 for k in range(j0, jt + 1)]
        kx = j0 + int(np.argmax(drs)); dr = float(max(drs))
        if dr < 2: continue
        kl = kx + int(np.argmin(ll[kx:min(kx + 6, jt + 1)])); DW = {}; LEG = (0, 0)
        tcl = int(tm(ixh[kl:kl + 1])[0]); clo = ll[kl]
        icl = idx.searchsorted(pd.Timestamp(tcl * 60, unit='s')); ib = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'))
        MH = M.h.values if v > 0 else -M.l.values
        if ib > icl + 1: kk = icl + int(np.argmax(MH[icl:ib])); up = (MH[kk] - clo) / a4; tk = int(tm(idx[kk:kk + 1])[0]); pk = float(v * MH[kk])
        else: up, tk, pk = 0.0, None, None
        prev = sorted({t for t in BY[v] if tcl < t < e['te'] - 30})
        jbt = ixh.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'))
        h1hi = [p for p in zz(hh[kl:jbt + 1], ll[kl:jbt + 1], 1.9 * AH[kl:jbt + 1]) if p[0] == 1 and p[1] > 0] if jbt > kl + 1 else []
        OUT[key(e)] = dict(st=int(tm(ixh[j0:j0 + 1])[0]), stp=float(v * hh[j0]), DW=DW, LEG=LEG, dr=dr, ctime=str(ixh[kl])[:16], clt=tcl, clp=float(v * clo), up=up, tk=tk, pk=pk, prev=prev, h1hi=bool(h1hi),
                           h1t=int(tm(ixh[kl + h1hi[0][1]:kl + h1hi[0][1] + 1])[0]) if h1hi else None, h1p=float(v * h1hi[0][2]) if h1hi else None,
                           cut=not (up >= 1.0 or prev or h1hi))
pickle.dump(OUT, open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3i.pkl', 'wb'))
print('候補', len(OUT), '切る', sum(o['cut'] for o in OUT.values()))
