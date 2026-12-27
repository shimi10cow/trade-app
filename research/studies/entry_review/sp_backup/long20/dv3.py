"""Inside the user's areas (review page, EURUSD 2016-17 + 2021-26): every M15 signal (correction-TL break / provisional Dow turn)
whose bar closes inside the area's time span.  Outcome without a stop: 10-day MFE - MAE (ATR H4), early adverse (1 day), +2 ATR4 before -1 ATR4.
Fine features at the entry moment; main comparison = the best signal vs the other signals of the SAME area (scene held constant).
python3 dv3.py (in long20, after dv1_prep.py)"""
import sys, pickle, numpy as np, pandas as pd
SP = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
sys.path.insert(0, '/home/user/trade-app'); sys.path.insert(0, SP)
from research.env_recognition import pivots as PV
from rvlib import areas, server_to_jst_min
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H1 = m.resample('1h').agg(agg).dropna(); H4 = m.resample('4h').agg(agg).dropna()
T15c = (m.index + pd.Timedelta(minutes=15)).values; H1c = (H1.index + pd.Timedelta(hours=1)).values; H4c = (H4.index + pd.Timedelta(hours=4)).values
n = len(m)
def atr(X, p=14):
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); return tr.rolling(p).mean().values
A1 = atr(H1); A4 = atr(H4); A15 = atr(m)
DW = pickle.load(open('dv1_dow.pkl', 'rb')); CT = pd.read_pickle('EURUSD_ctl.pkl')
prv1, maj1, prv4, maj4, prv15 = DW['H1']['prv'], DW['H1']['maj'], DW['H4']['prv'], DW['H4']['maj'], DW['M15']['prv']
ma20 = H1.c.rolling(20).mean().values; ma75 = H1.c.rolling(75).mean().values
m4_20 = H4.c.rolling(20).mean().values
p15 = PV.pivot_events(m, 'M15')
P15 = {k: np.array(sorted([(e['available_idx'], e['idx'], e['price']) for e in {x['id']: x for x in p15 if x['kind'] == k}.values()], key=lambda z: z[0]))
       for k in ('hi', 'lo')}
tj15 = server_to_jst_min(pd.DatetimeIndex(m.index + pd.Timedelta(minutes=15)))
AR = [a for a in areas('EURUSD')]
J = lambda d: int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(d)]))[0])
AR = [a for a in AR if J('2016-01-01') <= a['a'] <= J('2026-12-31')]
ctl_t = {(tf, s): np.sort(CT[(CT.tf == tf) & (CT.s == s)].te.values) for tf in ('H1', 'M15') for s in (1, -1)}
ctl_ncorr = {s: CT[(CT.tf == 'M15') & (CT.s == s)].set_index('te').n_corr for s in (1, -1)}
rows = []
for a in AR:
    s = a['s']; i0 = np.searchsorted(tj15, a['a']); i1 = np.searchsorted(tj15, a['b'], side='right')
    if i1 - i0 < 1: continue
    Hs = m.h.values if s > 0 else -m.l.values; Ls = m.l.values if s > 0 else -m.h.values; C = s * m.c.values
    box_lo, box_hi = (a['lo'], a['hi']) if s > 0 else (-a['hi'], -a['lo'])
    # signals: M15 CTL breaks and provisional Dow turns closing inside the area span (extend start 48h before the area, like the precision rule)
    j0 = np.searchsorted(tj15, a['a'] - 2880)
    sig = {}
    for te in ctl_t[('M15', s)]:
        i = np.searchsorted(T15c, te)
        if j0 <= i < i1: sig.setdefault(i, set()).add('TL')
    x = prv15 == s; st = np.where(x & ~np.r_[False, x[:-1]])[0]
    for i in st[(st >= j0) & (st < i1)]: sig.setdefault(int(i), set()).add('ダウ')
    seq = sorted(sig)
    for q, i in enumerate(seq):
        if i >= n - 100: continue
        en = C[i]; j1 = np.searchsorted(H1c, T15c[i], side='right') - 1; j4 = np.searchsorted(H4c, T15c[i], side='right') - 1
        a1, a4 = A1[j1], A4[j4]
        lb = max(0, i - 4 * 96); lo_i = lb + int(np.argmin(Ls[lb:i + 1])); low = Ls[lo_i]    # pullback low = lowest low of the last 4 days
        pl = P15['lo' if s > 0 else 'hi']; known = pl[(pl[:, 0] <= i) & (pl[:, 1] >= lo_i)]
        hl = [s * p for _, _, p in known]                                                     # confirmed M15 swing lows since the low
        h1t = ctl_t[('H1', s)]; k = np.searchsorted(h1t, T15c[lo_i]); h1_broken = k < len(h1t) and h1t[k] <= T15c[i]
        w = slice(i + 1, i + 961); w1 = slice(i + 1, i + 97)
        mfe, mae = (Hs[w].max() - en) / a4, (en - Ls[w].min()) / a4
        up2 = np.argmax(Hs[w] >= en + 2 * a4) if (Hs[w] >= en + 2 * a4).any() else 10 ** 9
        dn1 = np.argmax(Ls[w] <= en - a4) if (Ls[w] <= en - a4).any() else 10 ** 9
        prev_drop = (Hs[max(0, lo_i - 32):lo_i + 1].max() - low) / a1                          # speed of the drop into the low (8h)
        rows.append(dict(
            aid=a['id'], 期='旧' if a['a'] < J('2019-01-01') else '新', s=s, te=m.index[i] + pd.Timedelta(minutes=15), 順番=q + 1, 合図数=len(seq),
            種類='+'.join(sorted(sig[i])),
            安値から_ATR1=(en - low) / a1, 安値から_時間=(i - lo_i) / 4, 損切り幅_ATR4=(en - low) / a4,
            切り上げ済=int(len(hl) >= 1 and max(hl) > low + 1e-9), M15山谷数=len(hl),
            H1調整TL抜け後=int(h1_broken), H1仮ダウ順=int(prv1[j1] == s), H1主ダウ順=int(maj1[j1] == s),
            H4仮ダウ順=int(prv4[j4] == s), H4主ダウ順=int(maj4[j4] == s),
            H1MA並び順=int(s * (ma20[j1] - ma75[j1]) > 0), 価格_H1MA20上=int(en > s * ma20[j1]),
            価格_H4MA20との差_ATR4=(en - s * m4_20[j4]) / a4,
            箱の中=int(box_lo <= en <= box_hi), 安値が箱に届いた=int(low <= box_hi), 箱からの距離_ATR1=(en - box_hi) / a1,
            落ち方の速さ=prev_drop, 時間帯=int(pd.Timestamp(m.index[i]).hour),
            M15調整の長さ=float(ctl_ncorr[s].get(np.datetime64(T15c[i]), np.nan)),
            伸び=mfe, 逆行=mae, 差=mfe - mae, 逆行1日=(en - Ls[w1].min()) / a4, 先2ATR=int(up2 < dn1)))
X = pd.DataFrame(rows)
X['最良'] = X.groupby('aid').差.transform('max') == X.差
X.to_pickle('dv3_sig.pkl')
print('areas', X.aid.nunique(), 'signals', len(X), 'per area median', X.groupby('aid').size().median())
print(X.groupby('期').agg(n=('差', 'size'), 差=('差', 'mean'), 先2=('先2ATR', 'mean')).round(2))
