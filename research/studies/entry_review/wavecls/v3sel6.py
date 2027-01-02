"""1/2 V3（6 回目：押しの始まり＝線に向かってきた H1 のトレンドの始まり。H1 の点 3 つでも残す）。前は（5 回目：H1 の切り上げ・ダウを 1.9 × H1 ATR7 のジグザグで見る。他は 4 回目と同じ）。あなた「急落の安値からではなく、根拠の線の近くで、M15 のダウの点で安値を 3 点ぐらい取っているなら残す。TL は時間で線の値が変わるので、その時の線にどれだけ近いかで見る。
H1 のダウができているのも入れる。ダメなのは、ストーンと落ちて M15 のダブルボトムの 2 点だけで入るもの」。
急落：H1 の押し（触れる前 5 日の一番高い所から入りまで）に、4 時間で 2 ATR4 以上の急落（前と同じ）。買いで書く（売りは逆）。
残す条件（急落の安値から入りまで、どれか 1 つ）：
  a. H1 の安値の切り上げ（0.5 ATR4 のジグザグの谷が急落の安値より上）。
  b. H1 のダウ（a の後に、その前の H1 の山を越えた）。
  c. M15 のダウの点の安値（入りの回しと同じ幅：TL がある線は 0.5 ATR4、水平線だけなら M15 の ATR7 × 2.2）が、その時の線から 0.3 ATR4 以内（入りの『触れた』と同じ幅）に 3 点以上。入りの底も 1 点に数える。
どれもない → 切る。読むだけ。"""
import runpy, json, os, shutil, pickle, glob, sys, collections
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, ks, h4n, dn, n = G['L'], G['ks'], G['h4n'], G['dn'], G['n']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'; PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
key = lambda e: (e['_s'], e['te'], e['v'])
def zz(h, l, z):
    P = []; d = 0; eh, el = h[0], l[0]; hi_i = lo_i = 0
    for k in range(1, len(h)):
        zk = z[k] if hasattr(z, '__len__') else z
        if d >= 0 and h[k] >= eh: eh, hi_i = h[k], k
        if d <= 0 and l[k] <= el: el, lo_i = l[k], k
        if d >= 0 and eh - l[k] >= zk and hi_i < k or (d == 0 and eh - l[k] >= zk): P.append((1, hi_i, eh)); d = -1; el, lo_i = l[k], k
        elif d <= 0 and h[k] - el >= zk and lo_i < k or (d == 0 and h[k] - el >= zk): P.append((-1, lo_i, el)); d = 1; eh, hi_i = h[k], k
    return P
def lf(e):
    hk = e.get('hk') or e.get('line') or ''
    tl = [g for g in e.get('gx') or [] if 't2' in g and 'p2' in g and g['t2'] != g['t1'] and 'TL' in g['k']]
    if 'TL' in hk and tl:
        g = next((g for g in tl if g['k'] in hk), tl[0]); sl = (g['p2'] - g['p1']) / (g['t2'] - g['t1']); return True, (lambda t: e['lv'] + sl * (t - e['t0']))
    return ('TL' in hk), (lambda t: e['lv'])
tm = lambda ix: np.asarray((ix - pd.Timestamp(0)) // pd.Timedelta('1min'), dtype=np.int64)
OUT = {}
for s in PG:
    raw = pd.read_pickle(f'{SP}{s}_long_server.pkl'); M = raw.resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna(); H1 = raw.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    tr = np.maximum(M.h - M.l, np.maximum(abs(M.h - M.c.shift()), abs(M.l - M.c.shift()))).fillna(M.h - M.l); A7 = tr.ewm(alpha=1 / 7, adjust=False).mean().values
    trh = np.maximum(H1.h - H1.l, np.maximum(abs(H1.h - H1.c.shift()), abs(H1.l - H1.c.shift()))).fillna(H1.h - H1.l); AH = trh.ewm(alpha=1 / 7, adjust=False).mean().values
    for e in [e for e in L if e['_s'] == s]:
        nk = e.get('nk') or {}
        if nk.get('pn') is None or nk.get('pb') is None: continue
        v = e['v']; a4 = e['a4']; col = M.h.values if v > 0 else M.l.values; idx = None
        for o in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - o; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; off = o; break
        if idx is None: continue
        ixh = H1.index - off + pd.Timedelta('15min')
        t0 = pd.Timestamp(e['t0'] * 60, unit='s'); je = ixh.searchsorted(pd.Timestamp(e['te'] * 60, unit='s'))
        # 1/2 6 回目（あなた「何波も前ではなく、線に向かってきた H1 のトレンド全部を見る。途切れてレンジになっている所より前は見ない」）：
        #  H1 のダウ（1.9 × H1 ATR7）の点を触れた時から遡り、高値・安値の切り下げ（売りは切り上げ）が続く所までを押しの始まりとする。
        jw = ixh.searchsorted(t0 - pd.Timedelta(days=30)); jt = ixh.searchsorted(t0)
        HW = (H1.h.values if v > 0 else -H1.l.values)[jw:jt]; LWw = (H1.l.values if v > 0 else -H1.h.values)[jw:jt]
        if len(HW) < 10: continue
        PW = zz(HW, LWw, 1.9 * AH[jw:jt])[:-1]
        hs_ = [p for p in PW if p[0] == 1]; ls2 = [p for p in PW if p[0] == -1]
        if not hs_: continue
        st_ = hs_[-1]; nh = hs_[-1][2]; nl = min([p[2] for p in ls2 if p[1] > hs_[-1][1]] or [LWw[hs_[-1][1]:].min()])
        for p in reversed(PW):
            if p[1] >= st_[1]: continue
            if p[0] == -1:
                if p[2] > nl: nl = p[2]
                else: break
            else:
                if p[2] > nh: nh = p[2]; st_ = p
                else: break
        j0 = jw + st_[1]
        hh = (H1.h.values if v > 0 else -H1.l.values)[j0:je]; ll = (H1.l.values if v > 0 else -H1.h.values)[j0:je]
        if len(hh) <= 8: continue
        im = int(np.argmax(hh)); dr = [(max(hh[max(im, k - 4):k + 1]) - ll[k]) / a4 for k in range(im, len(hh))]
        if not dr or max(dr) < 2: continue
        kx = int(np.argmax(dr)) + im; kl = kx + int(np.argmin(ll[kx:kx + 6])); clo = ll[kl]
        Z = zz(hh[kl:], ll[kl:], 1.9 * AH[j0 + kl:je])   # 1/2 5 回目：H1 のダウ＝波の数えと同じ 1.9 × H1 の ATR7
        hl = [p for p in Z if p[0] == -1 and p[1] > 0 and p[2] > clo]
        dow = bool(hl) and any(p[0] == 1 and p[1] > hl[0][1] and p[2] > max([q[2] for q in Z if q[0] == 1 and q[1] < hl[0][1]] or [1e18]) for p in Z) or \
              bool(hl) and (hh[hl[0][1]:].max() > max([q[2] for q in Z if q[0] == 1 and q[1] < hl[0][1]] or [1e18]))
        istl, ln = lf(e); tcl = tm(ixh[j0 + kl:j0 + kl + 1])[0]
        TH = tm(ixh[j0 + kl:je]); h1p = [(int(TH[p[1]]), float(v * p[2])) for p in Z if p[0] == -1 and p[1] > 0] + [(int(nk['tb']), float(nk['pb']))]
        h1p = [(t, p) for t, p in h1p if abs(v * p - v * ln(t)) <= 0.3 * a4]   # 1/2 H1 の点でも線の近く（±0.3 ATR4）に 3 点あれば残す
        i0 = idx.searchsorted(pd.Timestamp(tcl * 60, unit='s')); i1 = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
        MH = (M.h.values if v > 0 else -M.l.values)[i0:i1]; ML = (M.l.values if v > 0 else -M.h.values)[i0:i1]; TT = tm(idx[i0:i1])
        pts = []; LW = {}
        if len(MH) > 2:
            for zn, zv in (('m', 0.5 * a4 if istl else 2.2 * A7[i0:i1]), ('s3', 0.3 * a4), ('s2', 0.2 * a4)):
                LW[zn] = [(int(TT[p[1]]), float(v * p[2]), float(v * ln(TT[p[1]]))) for p in zz(MH, ML, zv) if p[0] == -1 and p[1] < len(MH) - 1]
            Zm = zz(MH, ML, 0.5 * a4 if istl else 2.2 * A7[i0:i1])
            lows = [(p[1], p[2]) for p in Zm if p[0] == -1 and p[1] < len(MH) - 1]
            lows.append((len(MH) - 1, v * nk['pb']))
            pts = [(int(TT[i]), float(v * x)) for i, x in lows if abs(x - v * ln(TT[i])) <= 0.3 * a4]
        OUT[key(e)] = dict(h1p=h1p, st=int(tm(ixh[j0:j0 + 1])[0]), stp=float(v * hh[0]) if False else float((H1.h.values if v > 0 else H1.l.values)[j0]), hl=bool(hl), dow=bool(dow), n3=len(pts), pts=pts, cut=not (hl or dow or len(pts) >= 3),
                           ctime=str(ixh[j0 + kx])[:16], LW=LW, pb=float(nk['pb']), tb=int(nk['tb']), lb=float(ln(nk['tb'])), a4=a4, v=v, dr=max(dr), clt=int(tcl), clp=float(v * clo), istl=istl)
pickle.dump(OUT, open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3e.pkl', 'wb'))
print('候補', len(OUT), '切る', sum(o['cut'] for o in OUT.values()))
