"""Auto-classify the hand-drawn areas from the user's own lines (trendlines, boxes) + H4 structure.  Times are JST minutes (as the page).
Type (what started the area): 推進TL反発 / 調整TLブレイク / 水平(ボックス)反発 / 水平(ボックス)ブレイク / H4ダウ転換 / H4高値安値更新(継続).
Environment (recorded only): 日足MA20/75 の向き, H4 ダウ, H4 MA20 の位置.  python3 autotag.py SYM  -> review/data/auto_SYM.json + a table."""
import sys, json, glob, pandas as pd, numpy as np
sys.path.insert(0, '/home/user/trade-app')
from mt5_ea.live.report import server_to_jst_min
import os; SP = os.environ.get('REVIEW_SP', '.')
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
xs = []
for f in (f'{SP}/xmbars/{sym}_M15.csv.gz', f'{SP}/bb/{sym}_M15.csv.gz'):
    try:
        m = pd.read_csv(f); m.columns = ['t', 'o', 'h', 'l', 'c', 'v'][:len(m.columns)]; m['t'] = pd.to_datetime(m.t); xs.append(m)
    except FileNotFoundError:
        pass
m = pd.concat(xs).drop_duplicates('t', keep='last').sort_values('t'); m = m[m.t >= '2018-06-01'].set_index('t')[['o', 'h', 'l', 'c']]
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
def bars(rule, k=2):
    X = m.resample(rule).agg(agg).dropna()
    X['ma20'] = X.c.rolling(20).mean(); X['ma75'] = X.c.rolling(75).mean()
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean()
    sh = X.h == X.h.rolling(2 * k + 1, center=True).max(); sl = X.l == X.l.rolling(2 * k + 1, center=True).min()
    X['swh'] = X.h.where(sh).shift(k).ffill(); X['swl'] = X.l.where(sl).shift(k).ffill()
    X['swh2'] = X.h.where(sh).dropna().shift(1).reindex(X.index).shift(k).ffill(); X['swl2'] = X.l.where(sl).dropna().shift(1).reindex(X.index).shift(k).ffill()
    X.index = pd.Index(server_to_jst_min(X.index)); return X[X.index > 0]        # index = JST minutes of the bar open
H1, H4, D1 = bars('1h'), bars('4h'), bars('1D')
objs = []
for f in glob.glob(f'{SP}/dbdump/areas/{sym}-*.json'):
    o = json.load(open(f)); objs += o.get('data', o)['objs']
areas = [x for x in objs if x['type'] in ('eb', 'es')]; lines = [x for x in objs if x['type'] in ('t', 'b', 'h')]
def lpx(l, t):                                                          # a trendline's price at time t (a ray from t1)
    if t < min(l['t1'], l['t2']) - 60: return None
    return l['p1'] + (l['p2'] - l['p1']) * (t - l['t1']) / ((l['t2'] - l['t1']) or 1)
def tag(a):
    s = 1 if a['type'] == 'eb' else -1; t2 = a.get('t2', a['t1']); st = min(a['t1'], t2)
    h4 = H4[H4.index < st].iloc[-1]; atr = h4.atr; tol = 0.35 * atr
    W = H1[(H1.index >= st - 36 * 60) & (H1.index <= st + 24 * 60)]           # the H1 bars around the area start
    pre = H1[(H1.index >= st - 72 * 60) & (H1.index <= st + 12 * 60)]
    hits = []
    for l in lines:
        tf = {'D1': '日足', 'H4': 'H4', 'H1': 'H1', 'M15': 'M15'}.get(l.get('tf'), '')
        if l['type'] == 't' and l.get('t2') is not None:
            k = (l['p2'] - l['p1']) / ((l['t2'] - l['t1']) or 1)
            px = np.array([lpx(l, t) if lpx(l, t) is not None else np.nan for t in W.index])
            if np.all(np.isnan(px)): continue
            if s * k > 0:      # trend-side line (buy: rising, below price): touched and held
                touch = (W.l.values <= px + tol) & (W.c.values > px - tol) if s > 0 else (W.h.values >= px - tol) & (W.c.values < px + tol)
                if np.nansum(touch): hits.append(('推進TL反発', tf))
            else:              # counter line (buy: falling, above price): closed through it
                pp = np.array([lpx(l, t) if lpx(l, t) is not None else np.nan for t in pre.index]); side = s * (pre.c.values - pp)
                if np.any(side[:-1] < 0) and np.any(side > 0) and np.nanargmax(side > 0) > 0: hits.append(('調整TLブレイク', tf))
        elif l['type'] in ('b', 'h'):
            if l['t1'] > st + 24 * 60: continue
            lo, hi = (min(l['p1'], l.get('p2', l['p1'])), max(l['p1'], l.get('p2', l['p1'])))
            if s > 0:
                held = ((W.l <= hi + tol) & (W.c > lo - tol)).any() and W.c.iloc[-1] > lo - tol
                broke = (pre.c.shift(1) < hi).any() and (pre.c > hi + 0.1 * atr).any() and pre.c.iloc[-1] > hi
            else:
                held = ((W.h >= lo - tol) & (W.c < hi + tol)).any() and W.c.iloc[-1] < hi + tol
                broke = (pre.c.shift(1) > lo).any() and (pre.c < lo - 0.1 * atr).any() and pre.c.iloc[-1] < lo
            near = (W.l.min() <= hi + tol) and (W.h.max() >= lo - tol)
            if broke and not ((W.c - (hi if s > 0 else lo)) * s < -tol).any(): hits.append(('水平ブレイク', tf))
            elif near and held: hits.append(('水平反発', tf))
    # H4 structure: the last opposite swing broken around the start
    H = H4[(H4.index >= st - 48 * 60) & (H4.index <= st + 12 * 60)]
    brk = ((H.c > H.swh) if s > 0 else (H.c < H.swl)).any()
    was_against = (h4.swh < h4.swh2 and h4.swl < h4.swl2) if s > 0 else (h4.swh > h4.swh2 and h4.swl > h4.swl2)
    if brk: hits.append(('H4ダウ転換' if was_against else 'H4高値安値更新', ''))
    d = D1[D1.index < st].iloc[-1]
    env = {'日足MA': '順' if s * (d.ma20 - d.ma75) > 0 else '逆',
           'H4ダウ': '順' if ((h4.swh > h4.swh2 and h4.swl > h4.swl2) if s > 0 else (h4.swh < h4.swh2 and h4.swl < h4.swl2)) else ('逆' if was_against else '混'),
           'H4 MA20': round(float(s * (h4.c - h4.ma20) / atr), 1)}
    order = ['推進TL反発', '水平反発', '水平ブレイク', '調整TLブレイク', 'H4ダウ転換', 'H4高値安値更新']
    tfo = {'H4': 0, '日足': 1, 'H1': 2, '': 3, 'M15': 4}
    hs = sorted(set(hits), key=lambda h: (order.index(h[0]), tfo.get(h[1], 5)))
    main = (hs[0][1] + ' ' + hs[0][0]).strip() if hs else '不明'
    return dict(id=a['id'], side='買' if s > 0 else '売', start=str(pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=st))[:13], type=main,
                all='・'.join(dict.fromkeys((h[1] + ' ' + h[0]).strip() for h in hs)), **env)
R = pd.DataFrame([tag(a) for a in areas]).sort_values('start')
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 80)
print(R.drop(columns='id').to_string(index=False)); print('\n', R.type.value_counts().to_string())
json.dump({r.id: dict(type=r.type, all=r.all, env=f"日足MA {r['日足MA']}・H4ダウ {r['H4ダウ']}・H4 MA20 {r['H4 MA20']:+}") for r in R.itertuples() for _ in [0]} if False else
          {r['id']: dict(type=r['type'], all=r['all'], env=f"日足MA {r['日足MA']}・H4ダウ {r['H4ダウ']}・H4 MA20 {r['H4 MA20']:+}") for r in R.to_dict('records')},
          open(f'{SP}/review/data/auto_{sym}.json', 'w'), ensure_ascii=False)
