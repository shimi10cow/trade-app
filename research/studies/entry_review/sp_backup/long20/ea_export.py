"""EA trades of a symbol -> review/data/ea_SYM.json for the page (with H4 / H1 MA20 distance and the D1 MA direction at entry)."""
import sys, json, pandas as pd, numpy as np
from rvlib import trades, bars, server_to_jst_min, SP
sym = sys.argv[1]; T = trades(sym); m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
def prep(X):
    X['ma20'] = X.c.rolling(20).mean(); X['ma75'] = X.c.rolling(75).mean()
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean(); return X
H1, H4, D1 = (prep(m.resample(r).agg(agg).dropna()) for r in ('1h', '4h', '1D'))
e1, e4, ed = H1.index + pd.Timedelta(hours=1), H4.index + pd.Timedelta(hours=4), D1.index + pd.Timedelta(days=1)
xj = server_to_jst_min(T.exit_t.fillna(T.t)); out = []
for i, r in T.iterrows():
    a = H1[e1 <= r.t].iloc[-1]; b = H4[e4 <= r.t].iloc[-1]; d = D1[ed <= r.t].iloc[-1]; s = r.side
    d4 = s * (b.c - b.ma20) / b.atr; num = lambda v: None if v is None or pd.isna(v) else round(float(v), 5)
    out.append(dict(k=r.key, src=r.src, s=int(s), t=int(r.tj), e=num(r.entry), sl=num(r.sl), xt=int(xj[i]), x=num(r.exit), R=round(float(r.R), 2),
                    g=int(np.digitize(d4, [-0.5, 0, 1])), d4=round(float(d4), 2), d1=round(float(s * (a.c - a.ma20) / a.atr), 2), tr=bool(s * (d.ma20 - d.ma75) > 0)))
json.dump({'sym': sym, 'trades': out}, open(f'{SP}/review/data/ea_{sym}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print(sym, len(out), 'trades', pd.Series([o['src'] for o in out]).value_counts().to_dict())
