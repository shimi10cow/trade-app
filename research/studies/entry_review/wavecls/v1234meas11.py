"""1/2 あなた「V1・V2・V3・V4 のチャートを、それぞれ 10 件ぐらい、微妙なラインのものを出して。並べ方は V1 → V2 → V3 → V4」:
共通：H1 の押しの始まり＝触れる前の、H1 の最後の山（買いなら、線に向かって下げ始めた H1 の高値、売りは逆）。
  H1 の足（M15 から作る）に 0.6 ATR4 のジグザグを掛け、触れた時より前の最後の山。最大 10 日さかのぼる。
V1（TL）・V2（水平線）：H1 の押しの始まりから入りまでの M15 で、線の向こうのヒゲの一番深い所（ATR4）と、線の向こうで閉じた本数。
  微妙な所＝一番深いヒゲが 0.3〜1.0 ATR4。TL は触れた時の値から gx の傾きで延ばす。
V3：H1 の押しの始まりから転換の底までの値幅（ATR4）と速さ（ATR4 ÷ 時間 × 10＝10 時間あたり）。H1 の調整 TL が引けたか（l3.has）。
  微妙な所＝速さが上から 2 割に入るもの、調整 TL あり 5 件・なし 5 件。
V4：ダウ転換の入りで、H1 の押しの始まりからネックまでの M15 の山が一度も切り下げていない（買い、売りは逆）。
  かつ、底が 1 つ前の M15 の谷から 0.3 ATR4 より離れている（ダブルボトムではない）。根拠が TL だけのものから 10 件。
過去のコメント（急・強すぎ・ただの高値更新 など）の入りで値を出して、決め方の確かめにする。
ページに出せる 7 通貨、同じ入りは 1 つの組にだけ。届いた・届かずを混ぜる。読むだけ。"""
import runpy, json, os, shutil, glob, collections
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, c, ks, HZK, h4n, dn, n = G['L'], G['c'], G['ks'], G['HZK'], G['h4n'], G['dn'], G['n']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'
PG = ['EURUSD','AUDUSD','GBPUSD','EURJPY','GBPJPY','AUDJPY','CADJPY','GOLD','USDCAD','USDJPY','BTCUSD']   # 1/2: 11 通貨（成績用）
def zig(h, l, zz):
    P = []; d = 0; eh, el = h[0], l[0]; hi_i = lo_i = 0
    for k in range(1, len(h)):
        if d >= 0 and h[k] >= eh: eh, hi_i = h[k], k
        if d <= 0 and l[k] <= el: el, lo_i = l[k], k
        if d >= 0 and eh - l[k] >= zz and hi_i < k or (d == 0 and eh - l[k] >= zz): P.append((1, hi_i, eh)); d = -1; el, lo_i = l[k], k
        elif d <= 0 and h[k] - el >= zz and lo_i < k or (d == 0 and h[k] - el >= zz): P.append((-1, lo_i, el)); d = 1; eh, hi_i = h[k], k
    return P
def slope(e):
    hk = e.get('hk') or e.get('line') or ''
    tl = [g for g in e.get('gx') or [] if 't2' in g and 'p2' in g and g['t2'] != g['t1'] and 'TL' in g['k']]
    if 'TL' in hk and tl:
        g = next((g for g in tl if g['k'] in hk), tl[0]); return 'TL', (g['p2'] - g['p1']) / (g['t2'] - g['t1'])
    return ('TL' if 'TL' in hk else '水平線'), 0.0
tm = lambda ix: np.asarray((ix - pd.Timestamp(0)) // pd.Timedelta('1min'), dtype=np.int64)
R = []
for s in PG:
    M = pd.read_pickle(f'{SP}{s}_long_server.pkl').resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    H1 = pd.read_pickle(f'{SP}{s}_long_server.pkl').resample('1h').agg({'h': 'max', 'l': 'min'}).dropna()
    for e in [e for e in L if e['_s'] == s]:
        nk = e.get('nk') or {}
        if nk.get('pn') is None or nk.get('pb') is None: continue
        v = e['v']; a4 = e['a4']; col = M.h.values if v > 0 else M.l.values; idx = None
        for o in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - o; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; off = o; break
        if idx is None: continue
        ixh = H1.index - off + pd.Timedelta('15min')   # H1 の足は M15 と同じずれ（M15 の表示は 15 分先）
        t0 = pd.Timestamp(e['t0'] * 60, unit='s'); j1 = ixh.searchsorted(t0, 'right'); j0 = ixh.searchsorted(t0 - pd.Timedelta(days=10))
        hh = (H1.h.values if v > 0 else -H1.l.values)[j0:j1]; ll = (H1.l.values if v > 0 else -H1.h.values)[j0:j1]
        if len(hh) < 5: continue
        P = [p for p in zig(hh, ll, 0.6 * a4) if p[0] == 1]
        if not P: continue
        ts = int(tm(ixh[j0 + P[-1][1]:j0 + P[-1][1] + 1])[0]); ps = v * P[-1][2]
        k, sl = slope(e); lv = lambda t: e['lv'] + sl * (np.asarray(t) - e['t0'])
        i0 = idx.searchsorted(pd.Timestamp(ts * 60, unit='s')); i1 = idx.searchsorted(pd.Timestamp(e['te'] * 60, unit='s'))
        if i1 - i0 < 2: continue
        t15 = tm(idx[i0:i1]); ln = lv(t15)
        w = v * (ln - (M.l.values if v > 0 else M.h.values)[i0:i1]) / a4; cd = v * (ln - M.c.values[i0:i1]) / a4
        size = v * (ps - nk['pb']) / a4; hrs = max(0.25, (nk['tb'] - ts) / 60)
        # V4：H1 の押しの始まりからネックまでの M15 の山と谷
        itn = idx.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s')); itb = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
        mh = (M.h.values if v > 0 else -M.l.values)[i0:itb]; ml = (M.l.values if v > 0 else -M.h.values)[i0:itb]
        Z = zig(mh, ml, 0.3 * a4) if len(mh) > 2 else []
        hi = [p for p in Z if p[0] == 1 and i0 + p[1] <= itn + 1]; lo = [p for p in Z if p[0] == -1 and i0 + p[1] < itn - 1]
        lower = any(hi[i][2] < hi[i - 1][2] - 1e-9 for i in range(1, len(hi)))   # 山の切り下げがあったか
        dbl = bool(lo) and abs(v * nk['pb'] - lo[-1][2]) <= 0.3 * a4
        e.update(_k=k, _ts=ts, _ps=ps, _w=float(w.max()), _n=int((cd > 0).sum()), _size=float(size), _spd=float(size / hrs * 10), _hrs=float(hrs),
                 _v4=('ダウ転換' in e['trig'] and e['nk'].get('k') == 'dow' and not lower and not dbl), _nhi=len(hi),
                 _lastlo=(float(v * lo[-1][2]) if lo else None), _lastlot=(int(tm(idx[i0 + lo[-1][1]:i0 + lo[-1][1] + 1])[0]) if lo else None))
        R.append(e)
import pickle; pickle.dump([{k: e[k] for k in ('_s','te','v') } | {k: e[k] for k in e if k.startswith('_')} for e in R], open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/R11.pkl','wb')); print('R', len(R))
