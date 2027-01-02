# 1/1 案（あなた OK「一回それでもう一度チャート見る。たくさん出していい。気になる所を出して。線は最後に調整 TL 扱いになる線だけでいい」）:
# H1 エントリー前の調整 TL を入りごとに 1 本だけ引く。
#  1 点目＝H1 のダウの点で、押しの始まり（入りの前 10 日で入りの向きに一番先の点＝底）の次の点。そこから引けなければ底。
#  2 点目＝1 点目より後の同じ向きの H1 のダウの点（入りまでに確定）を古い順に見て、引ける線へ次々引き直す（一番新しい線が最後に残る）。
#  引ける＝2 点の間のヒゲは線を 0.6 ATR まで、実体は 0.5 ATR まで（案③）抜けてよい。向きは押しの向き（売りなら右上がり）。
#  案①（狭めた）：線が割れた（H1 の終値が抜けた）後は、押しが割れる前の高値（売りなら）を越えるまで引き直さない。
import json, sys, numpy as np, pandas as pd
SPD = '/tmp/claude-0/s/784052288241/scratchpad'
def load(S, a, b):
    m = pd.read_pickle(f'{SPD}/{S}_long_server.pkl'); m = m[~m.index.duplicated()].sort_index() if not m.index.is_monotonic_increasing else m   # 1/2 BTCUSD の足に並びの乱れ・重なり 60 本（他の通貨は並んでいるので同じ）
    m = m[pd.Timestamp(a) - pd.Timedelta(days=20):pd.Timestamp(b) + pd.Timedelta(days=5)]
    H = m.resample('60min').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    sys.path.insert(0, SPD); from rvlib import server_to_jst_min
    T = np.asarray(server_to_jst_min(pd.DatetimeIndex(H.index)))   # 日本時間（ダウの点と同じ）
    tr = np.maximum(H.h - H.l, np.maximum(abs(H.h - H.c.shift()), abs(H.l - H.c.shift())))
    return T, H.o.values, H.h.values, H.l.values, H.c.values, tr.rolling(14, min_periods=1).mean().values, json.load(open(f'{SPD}/review/data/dow_{S}_H1.json'))['piv']
def line(D, te, v, WK=0.6, BD=0.5):
    T, o, h, l, c, A, PV = D; k = -1 if v < 0 else 1          # sell: the pullback goes up, the line runs on its lows (kind -1)
    s = 1 if v < 0 else -1                                    # +1: rising line under the lows
    P = [p for p in PV if p[1] == k and te - 10 * 1440 <= p[2] and p[4] <= te]
    if not P: return None
    i0 = min(range(len(P)), key=lambda i: P[i][3] * s)        # the pullback's start
    y = l if s > 0 else -h; yb = np.minimum(o, c) if s > 0 else -np.maximum(o, c); hy = h if s > 0 else -l
    for j in (i0 + 1, i0):
        if j >= len(P): continue
        p1 = P[j]; a = T.searchsorted(p1[2]); cur = None
        for p2 in P[j + 1:]:
            b = T.searchsorted(p2[2]); cb = T.searchsorted(p2[4])
            if b - a < 2 or (p2[3] - p1[3]) * s <= 0: continue
            if cur and cur[5]:   # the line broke before this point is known: redraw only after the pullback passed its high before the break
                jb = T.searchsorted(cur[5])
                if jb <= cb and hy[jb:cb + 1].max() <= hy[cur[6]:jb + 1].max(): continue
            idx = np.arange(a, b + 1); vv = y[a] + (y[b] - y[a]) * (idx - a) / (b - a); AT = A[b]
            if (vv - y[idx]).max() > WK * AT or (yb[idx] < vv - BD * AT).any(): continue
            sl = (y[b] - y[a]) / (b - a); br = 0
            for q in range(cb + 1, len(T)):
                if (c[q] if s > 0 else -c[q]) < y[a] + sl * (q - a): br = int(T[q]); break   # an H1 close beyond the line
                if T[q] > te + 3 * 1440: break
            cur = (p1[2], p1[3], p2[2], p2[3], int(T[cb]), br, a)
        if cur: return cur
    return None
if __name__ == '__main__':
    d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%m-%d %H:%M') if t else '-'
    mn = lambda x: pd.Timestamp(x).value // 60_000_000_000
    K = [('AUDJPY', '2023-12-12 22:45', -1, '12-08 02:00', '12-11 14:00'), ('AUDJPY', '2023-10-25 18:45', -1, '10-24 06:00', '10-25 01:00'), ('AUDJPY', '2023-12-14 07:00', -1, '12-08 10:00', '12-12 09:00'), ('AUDJPY', '2023-12-15 01:00', -1, '12-08 23:00', '12-12 09:00'), ('AUDJPY', '2023-11-18 03:00', 1, '11-16 18:00', '11-17 15:00'), ('AUDJPY', '2023-11-21 05:15', 1, '11-16 02:00', '11-16 18:00'), ('AUDJPY', '2023-12-28 22:30', 1, '12-27 22:00', '12-28 10:00'), ('AUDJPY', '2023-12-14 03:30', -1, '12-08 23:00', '12-12 09:00'),
         ('EURUSD', '2005-04-08 02:15', -1, '04-06 23:00', '04-07 20:00'), ('EURUSD', '2005-05-11 21:45', -1, '05-10 16:00', '05-11 13:00'), ('EURUSD', '2005-03-02 10:00', -1, '02-25 21:00', '03-01 12:00'), ('EURUSD', '2005-03-30 21:45', 1, '03-24 18:00', '03-28 06:00'), ('EURUSD', '2005-02-18 20:00', -1, '02-17 00:00', '02-18 12:00'), ('EURUSD', '2005-04-26 05:15', 1, '04-22 21:00', '04-25 15:00'), ('EURUSD', '2005-05-24 10:45', -1, '05-23 16:00', '05-24 01:00')]
    DD = {'AUDJPY': load('AUDJPY', '2023-10-01', '2024-01-01'), 'EURUSD': load('EURUSD', '2005-02-01', '2005-06-01')}
    ok = 0
    for S, te, v, a, b in K:
        r = line(DD[S], mn(te), v); g = (d(r[0]), d(r[2])) if r else None; hit = g == (a, b); ok += hit
        print(S, te, '売' if v < 0 else '買', '欲しい', a, '→', b, '| 出た', g, '割', d(r[5]) if r else '', '○' if hit else '×')
    print('合う', ok, '/', len(K))

# 1/1 案2（あなた：直近の 2 つのダウの点を結ぶ／押し目がなくスッと動いた所は H1 の線を引かない、範囲の基準は考えてよい）:
#  押しの中の点＝入りの前から遡って、押しの向きに並ぶ同じ向きの H1 のダウの点（売りなら、新しいほど高い安値）の続き。
#  2 つ以上ある時だけ引く。線＝その最後の 2 点。引けなければ（実体が 0.5 ATR より抜ける・ヒゲが 0.6 ATR より抜ける）1 点目を 1 つずつ前へ。
SKIP = int(__import__('os').environ.get('SKIP', '0'))
def line2(D, te, v, WK=0.6, BD=0.5):
    T, o, h, l, c, A, PV = D; k = -1 if v < 0 else 1; s = 1 if v < 0 else -1
    P = [p for p in PV if p[1] == k and te - 10 * 1440 <= p[2] and p[4] <= te]
    j = len(P) - 1
    while j >= 1 and j >= len(P) and (P[j][3] - P[j - 1][3]) * s <= 0: j -= 1   # (skipping the newest points was tried: 9→7 of 20, so none are skipped)
    if j < 1: return None
    ch = [P[j]]
    sk = 0
    for p in reversed(P[:j]):
        if (ch[0][3] - p[3]) * s > 0: ch.insert(0, p); sk = 0
        elif sk < SKIP: sk += 1                      # 1/1: a small point inside the row is stepped over (SKIP of them in a row)
        else: break
    if len(ch) < 2: return None
    y = l if s > 0 else -h; yb = np.minimum(o, c) if s > 0 else -np.maximum(o, c)
    p2 = ch[-1]; b = T.searchsorted(p2[2]); cb = T.searchsorted(p2[4])
    for p1 in reversed(ch[:-1]):
        a = T.searchsorted(p1[2])
        if b - a < 2: continue
        idx = np.arange(a, b + 1); vv = y[a] + (y[b] - y[a]) * (idx - a) / (b - a); AT = A[b]
        if (vv - y[idx]).max() > WK * AT or (yb[idx] < vv - BD * AT).any(): continue
        sl = (y[b] - y[a]) / (b - a); br = 0
        for q in range(cb + 1, len(T)):
            if (c[q] if s > 0 else -c[q]) < y[a] + sl * (q - a): br = int(T[q]); break
            if T[q] > te + 3 * 1440: break
        return (p1[2], p1[3], p2[2], p2[3], int(T[cb]), br, a, len(ch))
    return None

# 1/1 案3（あなた：同じ押しの後の入りでも、割れた押しの線を根拠に見たい（AUDJPY 12-14・12-15）。調整できそうならやってみて）:
#  入りの時の線（line2）に加え、その前に割れた線（入りの前 10 日で、点ができるたびに line2 を引き、入りまでに割れた一番新しい線）を持っておく。
#  割れた後、押しが割れる前の高値（売りなら）を越えていない（＝同じ押しの続き）で、入りの向きにも押しの始まり（線の 1 点目）を越えていない時は、割れた線を使う。
def line3(D, te, v):
    T, o, h, l, c, A, PV = D; k = -1 if v < 0 else 1; s = 1 if v < 0 else -1
    cur = line2(D, te, v); held = None
    for t in sorted({p[4] for p in PV if te - 10 * 1440 < p[4] <= te}, reverse=True):
        L = line2(D, t, v)
        if L and L[5] and L[5] <= te: held = L; break
    if not held and cur is None:   # 1/1 no line now (the newest point broke the row): the last line drawn in the last 10 days, while that pullback is not over
        for t in sorted({p[4] for p in PV if te - 10 * 1440 < p[4] <= te}, reverse=True):
            L = line2(D, t, v)
            if L: held = L; break
        if held:
            yy = l if s > 0 else -h; ja = T.searchsorted(held[2]); je = T.searchsorted(te)
            return None if yy[ja:je + 1].min(initial=1e9) < (held[1] if s > 0 else -held[1]) else held
    if not held: return cur
    if cur and cur[5] == held[5] and cur[:4] == held[:4]: return cur
    hy = h if s > 0 else -l; y = l if s > 0 else -h
    jb, je, ja = T.searchsorted(held[5]), T.searchsorted(te), held[6]
    newpb = hy[jb:je + 1].max(initial=-1e9) > hy[ja:jb + 1].max()                        # the pullback went on past its high before the break: a new line
    gone = (y[jb:je + 1].min(initial=1e9) if True else 0) < (held[1] if s > 0 else -held[1])   # price went past the line's 1st point the other way: that pullback is over
    if cur and cur[2] <= held[5]: return cur
    return cur if (newpb or gone) else held

# 1/1 案（あなた「H1 のダウになっていない所で引いている所がある。どうやったら引けるか。引きすぎるなら意味がない。確認して」）:
#  H1 で線が引けない時だけ、M15 のダウの点で引く。1 点目＝押しの始まり（入りの前 10 日で入りの向きに一番先の H1 か M15 の点）から新しい方へ、
#  2 点目＝その後の M15 の点（入りまでに確定、1 点目より押しの向きに先）。2 点の間は H1 の足で SPAN 本以上。引ける線のうち、2 点目が一番新しいもの。
def line4(D, M, te, v, WK=0.6, BD=0.5, SPAN=6, K=None, NEAR=None):
    r = line3(D, te, v)
    if r is not None: return r
    T, o, h, l, c, A, PV = D; k = -1 if v < 0 else 1; s = 1 if v < 0 else -1
    P = sorted([p for p in PV + M if p[1] == k and te - 10 * 1440 <= p[2] and p[4] <= te], key=lambda p: p[2])
    if len(P) < 2: return None
    i0 = min(range(len(P)), key=lambda i: P[i][3] * s)
    y = l if s > 0 else -h; yb = np.minimum(o, c) if s > 0 else -np.maximum(o, c)
    best = None
    for p1 in P[i0:i0 + (K or len(P))]:
        a = T.searchsorted(p1[2] // 60 * 60)
        for p2 in P:
            if p2[2] <= p1[2] or p2 in PV: continue
            b = T.searchsorted(p2[2] // 60 * 60)
            if b - a < SPAN or (y[b] - y[a]) * 1 <= 0 if s > 0 else b - a < SPAN or (y[b] - y[a]) <= 0: continue
            idx = np.arange(a, b + 1); vv = y[a] + (y[b] - y[a]) * (idx - a) / (b - a); AT = A[b]
            if (vv - y[idx]).max() > WK * AT or (yb[idx] < vv - BD * AT).any(): continue
            if NEAR and (te - p2[2] > NEAR * 60 or not any(((c[q] if s > 0 else -c[q]) < y[a] + (y[b] - y[a]) * (q - a) / (b - a)) for q in range(T.searchsorted(p2[4]) + 1, T.searchsorted(te) + 1))): continue   # 2nd point near the entry and the line broke before it
            if best is None or p2[2] > best[2] or (p2[2] == best[2] and p1[2] < best[0]):
                best = (p1[2] // 60 * 60, p1[3], p2[2] // 60 * 60, p2[3], p2[4], 0, a, 0)
        if best: break
    return best

# 1/1 案（あなた「大きく動き出す直前の高値を見ているかは分からないが、それで一回見てみて」）:
#  H1 で線が引けない時だけ、2 点目の候補に「押しの向きに大きく動き出す直前の足」を使う。
#  その足＝自分の足か次の足の実体が押しの向きに BIG ATR 以上で、その足の高値（売りなら安値）が前後 1 本より先。1 点目は H1 のダウの点（押しの始まりから）。
def line5(D, te, v, WK=0.6, BD=0.5, SPAN=4, BIG=1.0, NEAR=48):
    r = line3(D, te, v)
    if r is not None: return r
    T, o, h, l, c, A, PV = D; k = -1 if v < 0 else 1; s = 1 if v < 0 else -1
    P = [p for p in PV if p[1] == k and te - 10 * 1440 <= p[2] and p[4] <= te]
    if not P: return None
    i0 = min(range(len(P)), key=lambda i: P[i][3] * s)
    y = l if s > 0 else -h; yb = np.minimum(o, c) if s > 0 else -np.maximum(o, c)
    mv = (o - c) * (-1 if s > 0 else 1)          # body in the pullback's direction (sell: the pullback goes up → c - o)
    ie = T.searchsorted(te)
    for p1 in P[i0:]:
        a = T.searchsorted(p1[2]); best = None
        for b in range(a + SPAN, ie - 1):
            if te - T[b] > NEAR * 60: continue
            if max(mv[b], mv[b + 1]) < BIG * A[b] or not (y[b] <= y[b - 1] and y[b] <= y[b + 1]) or (y[b] - y[a]) <= 0: continue
            idx = np.arange(a, b + 1); vv = y[a] + (y[b] - y[a]) * (idx - a) / (b - a); AT = A[b]
            if (vv - y[idx]).max() > WK * AT or (yb[idx] < vv - BD * AT).any(): continue
            best = (p1[2], p1[3], int(T[b]), float(y[b] * (1 if s > 0 else -1)), int(T[b + 1]), 0, a, 0)
        if best: return best
    return None
