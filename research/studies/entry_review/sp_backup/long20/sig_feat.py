"""Candidate ① (trend-side TL type): what separates signals inside the user's areas from those outside?  Also: does the auto H4 TL match the user's drawn TLs?
python3 sig_feat.py SYM"""
import sys, json, glob, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
from sig_grid import *   # H1, h4, d1, c, tj, A, ENV, TRIG, tlb, tls, kb, ks, win, fwd_hi, fwd_lo, atr4, missed
from sig_grid import sym
pd.set_option('display.width', 250)
atr = h4.atr.values
def label(i, s):
    t = tj[i]
    for a in A:
        if a['s'] == s and a['a'] <= t <= a['b']: return '中', a
    if any(a['s'] != s and a['a'] <= t <= a['b'] for a in A): return '逆', None
    ha = min([(t - a['b']) / 60 for a in A if a['s'] == s and t > a['b']] or [1e9]); hb = min([(a['a'] - t) / 60 for a in A if a['s'] == s and t < a['a']] or [1e9])
    return ('直前' if hb <= 48 and hb < ha else '遅すぎ' if 72 < ha <= 336 else '直後' if ha <= 72 else '無関係'), None
def run(envs, trig):
    rows = []
    for s in (1, -1):
        mk = TRIG[trig](s).copy()
        for e in envs: mk &= ENV[e](s)
        last = -10 ** 9; prev_anchor = None; n_on_tl = 0
        for i in np.where(mk & win)[0]:
            if tj[i] - last < 12 * 60 or i + 1 >= len(c): continue
            last = tj[i]
            anc = (h4.swl_t.iloc[i], h4.swl2_t.iloc[i]) if s > 0 else (h4.swh_t.iloc[i], h4.swh2_t.iloc[i])
            n_on_tl = n_on_tl + 1 if anc == prev_anchor else 1; prev_anchor = anc
            tlv, k = (tlb[i], kb[i]) if s > 0 else (tls[i], ks[i])
            t_now = H1.index[i] + pd.Timedelta(hours=1)
            sw = h4.swl.values[i] if s > 0 else h4.swh.values[i]          # last pullback extreme (TL anchor 2)
            ext = h4.swh.values[i] if s > 0 else h4.swl.values[i]         # last H4 swing extreme in trend direction
            hi60 = H4.h.rolling(60).max().reindex(h4.index, method='ffill') if False else None
            p, a = label(i, s)
            rows.append(dict(i=i, s=s, pos=p, area_typ=a['typ'] if a else '',
                TL傾き_ATR日=s * k * 86400 / atr[i], TL年齢_日=(t_now - anc[1]).total_seconds() / 86400, 支点間隔_日=(anc[0] - anc[1]).total_seconds() / 86400,
                TL距離_ATR=s * (c[i] - tlv) / atr[i], 押し安値から_ATR=s * (c[i] - sw) / atr[i], 直近高値まで_ATR=s * (ext - c[i]) / atr[i],
                押しからの経過_日=(t_now - anc[0]).total_seconds() / 86400, TL上の何回目=n_on_tl,
                H4_MA20距離=s * (c[i] - h4.ma20.values[i]) / atr[i], H4_MA20_75差=s * (h4.ma20.values[i] - h4.ma75.values[i]) / atr[i],
                日足MA20_75差=s * (d1.ma20.values[i] - d1.ma75.values[i]) / d1.atr.values[i], H4ストキャス=h4.K.values[i] if s > 0 else 100 - h4.K.values[i]))
    return pd.DataFrame(rows)
if __name__ == '__main__':
    envs = ['H4 MA20>75順', 'H4自動推進TLの上(1ATR内)']; trig = 'H1 戻り高値(押し安値)ブレイク'
    D = run(envs, trig); D['grp'] = np.where(D.pos.isin(['中', '直前']), 'エリア内+直前', np.where(D.pos == '遅すぎ', '遅すぎ', 'その他外'))
    print(f'{sym} 案①: {len(D)} signals', D.pos.value_counts().to_dict())
    F = [c_ for c_ in D.columns if c_ not in ('i', 's', 'pos', 'area_typ', 'grp')]
    print(D.groupby('grp')[F].median().T.round(2).to_string())
    # for each feature: in-area share by quartile
    print('\n特徴ごと: 4分位でのエリア内(+直前)の割合%  (全体', round(D.grp.eq('エリア内+直前').mean() * 100), '%)')
    for f in F:
        q = pd.qcut(D[f].rank(method='first'), 4, labels=False); g = D.groupby(q).agg(lo=(f, 'min'), hi=(f, 'max'), inn=('grp', lambda x: round((x == 'エリア内+直前').mean() * 100)))
        print(f'{f:14s}', '  '.join(f'[{r.lo:.2f}~{r.hi:.2f}] {r.inn}%' for r in g.itertuples()))
    D.to_pickle(f'{sym}_sigfeat.pkl')
    # auto TL vs the user's drawn TLs (side by slope, checked over 5 days after the 2nd point)
    U = []
    for f in glob.glob(f'dbdump/areas/{sym}-*.json'):
        o = json.load(open(f)); U += [x for x in o.get('data', o)['objs'] if x['type'] == 't' and x.get('tf') in ('H4', 'D1')]
    res = []
    for x in U:
        (ta, pa), (tb, pb) = sorted([(x['t1'], x['p1']), (x['t2'], x['p2'])]); s = 1 if pb > pa else -1; sl = (pb - pa) / (tb - ta)
        idx = np.where((tj >= tb) & (tj <= tb + 5 * 1440))[0]
        if not len(idx): continue
        u = pa + sl * (tj[idx] - ta); au = tlb[idx] if s > 0 else tls[idx]; ok = (kb[idx] > 0) if s > 0 else (ks[idx] < 0)
        d = np.abs(au - u) / atr[idx]
        res.append(dict(tf=x['tf'], side=s, 一致率=np.mean(ok & (d <= 0.5)), 中央差ATR=np.nanmedian(np.where(ok, d, np.nan)) if ok.any() else np.nan))
    R = pd.DataFrame(res)
    print('\nあなたのTL vs 自動TL（2点目から5日間、0.5ATR以内で一致した時間の割合）')
    print(R.groupby('tf').agg(本数=('side', 'size'), 平均一致率=('一致率', 'mean'), ほぼ一致した本数=('一致率', lambda x: (x > 0.5).sum()), 差の中央値ATR=('中央差ATR', 'median')).round(2).to_string())
