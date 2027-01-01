# 12/26: the view counter shared by the hindsight count (vwave.py) and the as-of-time count (vnow.py), so both use the same rules.
# views(W, A, hmarks, now): W = a loaded dwave module (its TF), A = pivots (alternating), hmarks = the higher TF's marks (for NEST),
# now = None for hindsight, or a JST minute: then the still-running wave and the pending pullback are shown as 「n（途中）」「n（なら）」.
import os, json, bisect
def params(TF):
    E = os.environ
    KA = float(os.environ.get('KA', '0.5'))
    OV = TF in os.environ.get('OV', '-')
    DR = os.environ.get('DR', '1') == '1'
    R2 = TF in os.environ.get('R2', 'W1D1')
    RT = float(os.environ.get('RT', '0.7'))
    BIG = float(os.environ.get('BIG', '8')) if TF in os.environ.get('BIGTF', 'D1') else 0
    KDN = TF in os.environ.get('KDN', 'H4').split(',')
    KS = float(os.environ.get('KS', '0.8'))
    NEST = os.environ.get('NEST', '1') == '1'
    NESTAT = os.environ.get('NESTAT', 'even').split(',')
    KR = os.environ.get('KR', '0') == '1'
    MB = int(os.environ.get('MB', '2')) if TF in os.environ.get('MBTF', 'H4,H1').split(',') else 0
    NBR = TF in os.environ.get('NBR', '-').split(',')   # 1/1 (user: 「週末はまずダメ、絶対修正」): pullback length in real bars (weekend not counted), off by default
    WK = float(os.environ.get('WK', '0')) if TF in os.environ.get('WKTF', 'H1').split(',') else 0   # 1/1 (user: 「ヒゲだけの押し…谷になってない」): off by default
    WKV = os.environ.get('WKV', '1')   # 1/1 (user EURUSD 2024-09-10 「案 1 がいい」): '2' = the wick's own bar ATR, and the wick ≥ half the pullback
    DBG = os.environ.get('DBG') == TF   # 1/1: print why a pullback was not a wave (debug only)
    MB4 = int(os.environ.get('MB4', '0')) if TF in os.environ.get('MB4TF', 'H1').split(',') else 0   # 1/1 (user: 「3 波が長めに来る」): the pullback after wave 3 or later needs MB4 bars, else the wave goes on (off by default)
    KD = float(os.environ.get('KD', '2')) if TF in os.environ.get('KDTF', 'W1,H4,H1').split(',') else 0
    W3C = TF in os.environ.get('W3C', 'W1,D1,H4,H1').split(',')
    W3V = float(os.environ.get('W3V', '0.9' if TF == 'D1' else '1.0'))
    BX = float(os.environ.get('BX', '0')) if TF in os.environ.get('BXTF', 'H4') else 0
    KB = float(os.environ.get('KB', '0.3'))
    DRM = TF in os.environ.get('DRM', '-').split(',')       # keep the Dow line when the record is only the same wave (double bottom)
    DRMY = float(os.environ.get('DRMY', '0.5'))
    RV = TF in os.environ.get('RV', 'H4').split(',')        # v4 (12/26, user 「案2でいきましょう」): restart when the opposite view reaches 3 inside the pullback
    RVD = float(os.environ.get('RVD', '0.3'))                  # RV only when that low comes within RVD ATR of the Dow line
    NE = float(os.environ.get('NE', '0')) if TF in os.environ.get('NETF', 'H1').split(',') else 0   # near-equal double top / bottom (ATR)
    NEK = os.environ.get('NEK', '0') == '1'; NEL = os.environ.get('NEL', '0') == '1'
    SB = TF in os.environ.get('SB', '-').split(',')         # a pullback made inside one single bar is not a wave
    MAHF = os.environ.get('MAHF', '0') == '1'                # 12/31 案 1 (user: 「4 時間が推進 1 波の中を 5 波で数えたい」): with MAH, an H4 even wave still restarts H1
    NESTP = TF in os.environ.get('NESTP', '-').split(',')   # 1/1 (user EURUSD 2026-07-13: 「4 時間の点ができると、仕切り直して数えるのは入れてもいい」): the higher TF's pending pullback end 「n（なら）」 (even n) also restarts this TF
    PEND = TF in os.environ.get('PEND', '-').split(',')   # 1/1 (user AUDJPY 2026-04-28: 「3 波の途中で入ってるのに 4 波扱い」「押し 7 本に届くまで」): a pullback after wave n>=3 is shown as 「n+1（なら）」 only once it has MB4 bars (as the count does, deep or not); before that the wave n goes on
    MAH = TF in os.environ.get('MAH', '-').split(',')
    HEND = TF in os.environ.get('HEND', '-').split(',')   # 1/1 A5 (user: 「上の時間足の高値ができて、安値を更新できずに、上の時間足の実体でその高値を抜けたら、下の時間足の数えを終わり。新しい起点は 3 波の後で一番高い高値（更新したら動かす）。逆向きの数えは 3 波の先から数え直す」): off by default       # 12/31 (user: 「MA がクロスした後、トレンドが出てる間はその向きにはカウントし直さない。逆のクロスで切り替え、その時は今までと同じようなカウントに」): off by default
    return {k: v for k, v in locals().items() if k not in ('E',)}
HENDLOG = []   # 1/1 HEND: where counts ended (for the page)
HTFW = {}   # 1/1 HEND: the higher TF's module and its pivots known at `now`, set by the caller (vnow.snapshot): {TF: (HW, HA)}
def views(W, A, hmarks, now=None, B=None):
    TF = W.TF; g = params(TF); globals().update(g); atr = W.atr; di = W.di
    HTF = {'D1': 'W1', 'H4': 'D1', 'H1': 'H4'}.get(TF) if NEST else None
    FORCE = {1: set(), -1: set()}
    if HTF and hmarks is not None:
        HB = {'W1': 10080, 'D1': 1440, 'H4': 240}[HTF]; AT = [x[2] for x in A]
        for m in hmarks:
            tx = m['txt']
            if NESTP and tx.endswith('（なら）') and tx[:-4].isdigit() and not m.get('prov'): tx = tx[:-4]   # only once that H4 point is a Dow point (user: 「4 時間の点ができると」)
            if not (tx == '起点' and '起点' in NESTAT or (tx.isdigit() and int(tx) % 2 == 0 and (NESTAT == ['even'] or tx in NESTAT))): continue
            v = m['vw']; c = [x for x in A[bisect.bisect_left(AT, m['t'] - HB):bisect.bisect_right(AT, m['t'] + HB)] if x[1] == -v]
            if c: FORCE[v].add(min(c, key=lambda x: v * x[3])[0])
    # as of `now`: only bars already closed (a bar's time is its open, so it is closed once its open + BL <= now)
    BT = [x[2] for x in B] if B else []
    fcb = W.first_close_beyond if now is None else (lambda t0, t1, lvl, side: W.first_close_beyond(t0, min(t1, now - W.BL), lvl, side))
    if MAH:   # 20・75 SMA on this TF's closes; a view d is held while 20 is beyond 75 in d's direction at the pivot's bar
        import numpy as _np, pandas as _pd; _c = W.d1.c; _m20 = _c.rolling(20).mean().to_numpy(); _m75 = _c.rolling(75).mean().to_numpy()
    hold = (lambda d, t: (lambda i: not _np.isnan(_m75[i]) and d * (_m20[i] - _m75[i]) > 0)(di(t))) if MAH else (lambda d, t: False)
    HW_ = HTFW.get(TF) if HEND else None; HAT = [x[2] for x in HW_[1]] if HW_ else []; ENDX = {1: set(), -1: set()}; ENDF = {}
    def count(d):
        held = []; out = []; org = None; rec = None; lo = None; corr = None; n = 1; dowref = None; lastopp = None; p1 = None; oddp = []; omark = None; ih = None
        def restart(p):
            nonlocal org, rec, lo, corr, n, dowref, lastopp, p1, oddp, omark, ih, held
            held = []; ih = None; org = p; rec = None; lo = None; corr = None; n = 1; dowref = None; lastopp = None; p1 = None; oddp = []
            omark = dict(t=p[2], p=p[3], txt='起点', vw=d); out.append(omark)
        def hend(t):
            # A5: wave n>=3 made its extreme rec; a higher-TF high (sell) made after rec, then a higher-TF close beyond that high by time t
            # (rec not updated since) ends this count: mark wave n, restart from the most extreme opposite pivot since rec
            if not (HEND and HW_ and n >= 3 and rec is not None and lo is not None): return False
            HWm, HA = HW_
            for q in HA[bisect.bisect_right(HAT, rec[2]):bisect.bisect_left(HAT, t)]:
                if q[1] != -d: continue
                tb = HWm.first_close_beyond(q[2] + HWm.BL, (t if now is None else min(t, now)) - HWm.BL, q[3], -d)
                if tb is not None and tb + HWm.BL <= t:
                    ENDX[-d].add(rec[0]); HENDLOG.append(dict(tf=TF, vw=d, n=n, rt=rec[2], rp=rec[3], qt=q[2], qp=q[3], tb=int(tb), htf=HWm.TF)); out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d))
                    restart(lo); return True
            return False
        for p in A:
            hend(p[2])   # A5 (a higher high after this, sell, moves the new origin: the usual 'beyond the origin' rule below)
            if p[1] == -d:
                if p[0] in RVF.get(d, {}) and rec is not None and rec[2] <= RVF[d][p[0]] and org is not None and p[0] != org[0] \
                   and d * (p[3] - (dowref or org)[3]) < RVD * atr[di(p[2])]:
                    out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d)); restart(p); continue
                if held and not hold(d, p[2]):
                    # MAH: the hold is over (20・75 no longer in d's direction) and the Dow line was broken during it with no new record since:
                    # count as the usual rules would have by now — the view ended at the break and restarts from the deepest low since
                    q = min(held + [p], key=lambda x: d * x[3])
                    if rec is not None: out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d))
                    restart(q); continue
                if (p[0] in FORCE[d] or p[0] in ENDF.get(d, ())) and org is not None and p[0] != org[0] and (MAHF or not hold(d, p[2])):
                    if rec is not None: out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d))
                    restart(p); continue
                if org is None or d * (p[3] - org[3]) < 0:            # beyond the origin: new origin, count again
                    if omark and n == 1: out.remove(omark)
                    restart(p); continue
                if rec is None: continue
                # 12/26 (user, W1 2023-24 sell / D1 2005 sell): while aiming at 3, the wave-2 pullback is set by its first swing; a later
                # swing beyond it (before a new record) cancels the 1-2: count again from there
                # RT: only when the pullback has taken back most of wave 1 (user D1 2005-04-21: 「あんまり大きく抜けていない」→ still 2)
                rt = RT == 0 or (rec is not None and abs(rec[3] - org[3]) > 0 and (p[3] - rec[3]) / (org[3] - rec[3]) >= RT)
                if R2 and rt and n == 1 and p1 is not None and d * (p[3] - p1[3]) < 0 and fcb(p1[2], p[2] + W.BL, p1[3], -d):
                    out.append(dict(t=rec[2], p=rec[3], txt='1', vw=d)); out.append(dict(t=p1[2], p=p1[3], txt='2', vw=d)); restart(p); continue
                if p1 is None: p1 = p
                lastopp = p
                lo = p if lo is None or d * (p[3] - lo[3]) < (-NE * atr[di(p[2])] if NEL else 0) else lo
                ref = (corr or org) if TF == 'W1' else (dowref or org)
                # 12/26 (user, D1 2005-04-21): a break that is not much beyond the 戻り高値 does not end the view (BX ATR on the close)
                if d * (p[3] - ref[3]) < 0 and fcb(rec[2], p[2] + W.BL, ref[3] - d * BX * atr[di(p[2])], -d):
                    if hold(d, p[2]): held.append(p); continue   # MAH: the 押し安値 broke but 20・75 still point d's way: a deep pullback, the count goes on
                    out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d))   # the wave in progress ends here; the view is over
                    restart(p)
                continue
            if rec is None: rec = p; ih = None; continue
            if d * (p[3] - rec[3]) <= 0:                              # lower high inside the pullback
                # 12/26 (user D1 2006: 10/13→12/05 is one big wave, a weekly-size wave): after a wave 1 of BIG ATR or more, a Dow turn
                # inside the pullback (a higher inner high) starts a new count from the low before it
                if BIG and n == 1 and lastopp is not None and ih is not None and d * (p[3] - ih[3]) > 0 and d * (rec[3] - org[3]) >= BIG * atr[di(rec[2])]:
                    out.append(dict(t=rec[2], p=rec[3], txt='1', vw=d)); q = lastopp; restart(q); rec = p; ih = None; continue
                ih = p; continue
            ih = None; held = []   # MAH: a new record — the trend went on
            a = atr[di(p[2])]
            if NE and d * (p[3] - rec[3]) < NE * a:
                # 12/26 (user H1 2005-03-15 「ダブルボトムみたいな形…普通に 4 波」, H1 2011-03-23): a new extreme only just past the record is a
                # double top / bottom: the same wave, and the swing between is not the Dow line
                if not NEK: rec = p
                continue
            dowref0 = dowref
            if (lastopp if DR else lo) is not None: dowref = lastopp if DR else lo        # 12/26 (H4 2016): Dow 押し安値 = the swing just before the record, not the deepest
            # FK (finer swings, off by default): the Dow 押し安値 is the last finer swing low between that swing and this record, if higher
            if B and dowref is not None:
                f = [x for x in B[bisect.bisect_right(BT, dowref[2]):bisect.bisect_left(BT, p[2])] if x[1] == -d and d * (x[3] - dowref[3]) > 0]
                if f: dowref = f[-1]
            # 12/26 (user H4 2005-02-16: 「ローソク足 1 本で高値安値を見ているのは外したい」): a pullback made inside one bar (high → low
            # in 1 bar) followed by only a small push (< KS ATR) is not a wave
            nb = (lambda: (di(lo[2]) - di(rec[2])) if NBR else (lo[2] - rec[2]) / W.BL)   # pullback length in bars
            short = lo is not None and MB and nb() < MB and d * (p[3] - rec[3]) < KS * a
            short = short or (MB4 and n >= 3 and lo is not None and nb() < MB4)   # 1/1 MB4: 4 波以上の押しは MB4 本以上（深さ・次の伸びは問わない）
            if WK and lo is not None and not short:
                # WK: the pullback's low (high) bar has a wick ≥ WK ATR beyond its body, and the bodies took back < 1/3 of the pullback: a wick only, not a wave
                _o, _c = W.d1.o.to_numpy(), W.d1.c.to_numpy(); i0, i1 = di(rec[2]), di(lo[2])
                if i1 > i0:
                    top = [max(_o[i], _c[i]) for i in range(i0, i1 + 1)]; bot = [min(_o[i], _c[i]) for i in range(i0, i1 + 1)]
                    if d > 0: tail = bot[-1] - lo[3]; body = top[0] - min(bot[1:])
                    else: tail = lo[3] - top[-1]; body = max(top[1:]) - bot[0]
                    if WKV == '2': short = tail >= WK * atr[i1] and tail >= abs(rec[3] - lo[3]) / 2 and body < abs(rec[3] - lo[3]) / 3
                    else: short = tail >= WK * a and body < abs(rec[3] - lo[3]) / 3
            short = short or (SB and lo is not None and lo[2] == rec[2])   # 12/26 (user H1 2011-03-23 17:00: 「一本で高値安値はやりすぎ」)
            deep = lo is not None and KD and (n == 1 or KDN) and d * (rec[3] - lo[3]) >= KD * a       # 12/26 (W1 2018 / 2023): a deep pullback counts even if the next push is small
            w3 = W3C and n == 3 and oddp and d * (rec[3] - oddp[-1]) < W3V * a  # agreed: wave 3 must go ≥1 ATR past wave 1, else it goes on
            if lo is None or short or (d * (p[3] - rec[3]) < KA * a and not deep) or w3 or (TF == 'W1' and not W.is_wave(rec, lo, d)) \
               or (OV and len(oddp) >= 1 and n == 3 and d * (lo[3] - oddp[-1]) < 0):
                if DBG and lo is not None: print('DBG', TF, d, 'n', n, 'rec', rec[2], 'lo', lo[2], 'p', p[2], 'short' if short else '', 'KA' if (d * (p[3] - rec[3]) < KA * a and not deep) else '', 'w3' if w3 else '', 'OV' if (OV and len(oddp) >= 1 and n == 3 and d * (lo[3] - oddp[-1]) < 0) else '')
                # not clearly a new wave, or (12/26, user W1 2018 / 2023) a pullback back into the previous impulse's range (Elliott: 4 can't
                # overlap 1): the same wave goes on
                if DRM and lo is not None and d * (p[3] - rec[3]) < DRMY * a: dowref = dowref0   # 12/26 (user H1 2005-03-15 「ダブルボトム」): a new extreme only just past the record keeps the Dow line
                rec = p; lo = None; lastopp = None; p1 = None; continue
            if corr is not None and d * (lo[3] - corr[3]) < KB * a:
                if DBG: print('DBG', TF, d, 'n', n, 'rec', rec[2], 'lo', lo[2], 'p', p[2], 'KB（前の押しと同じ所）')
                # pullback back to the same place (or deeper) as the last one: one correction — move the even wave there
                for m in out[::-1]:
                    if m['txt'] == str(n - 1) and m['vw'] == d: m.update(t=lo[2], p=lo[3]); break
                corr = lo; rec = p; lo = None; lastopp = None; p1 = None; continue
            out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d)); out.append(dict(t=lo[2], p=lo[3], txt=str(n + 1), vw=d))
            oddp.append(rec[3]); corr = lo; n += 2; rec = p; lo = None; lastopp = None; p1 = None
        if now is not None: hend(now + 1)
        if rec is not None: out.append(dict(t=rec[2], p=rec[3], txt=str(n) + '（途中）', vw=d))
        pq = now is None or not (PEND and MB4 and n >= 3 and lo is not None and rec is not None) or (di(now) - di(rec[2])) >= MB4   # the count itself keeps a pullback under MB4 bars in wave n even when deep
        if now is not None and lo is not None and pq: out.append(dict(t=lo[2], p=lo[3], txt=str(n + 1) + '（なら）', vw=d, **({'prov': 1} if lo[0] == -1 and os.environ.get('NESTP') else {})))   # 1/1 prov: the leg still running (not a Dow point yet), only marked when NESTP is set
        return out
    def kari(o):
        # 12/26 (user, D1 2005): a 1 is only sure once 3 is made (double bottom / top) — a 1・2 with no 3 is 仮
        for i, m in enumerate(o):
            if m['txt'] in ('1', '2'):
                nxt = next((x for x in o[i + 1:] if x['txt'] == '起点' or x['txt'].startswith('3')), None)
                if nxt is None or nxt['txt'] == '起点': m['txt'] += '（仮）'
        return o
    RVF = {}
    if RV:
        # 12/26 (user H4 2024-02 「4 時間レベルの調整が入っているので、そこを起点に 1 から」, H4 2019-11 「ダウもう転換」): the opposite
        # view's wave 3 (a lower high and a lower low) inside this view's pullback restarts this view from that low
        AID = {(x[2], x[1]): x[0] for x in A}
        for v in (1, -1):
            o = None; RVF[-v] = {}
            for m in count(v):
                if m['txt'] == '起点': o = m['t']
                elif m['txt'] == '3' and o is not None and (m['t'], v) in AID: RVF[-v][AID[(m['t'], v)]] = o
    if HW_:   # pre-pass: where each count ended by A5, so the opposite count restarts from that wave-3 extreme
        count(1); count(-1); ENDF = {k: set(v) for k, v in ENDX.items()}; ENDX = {1: set(), -1: set()}
    HENDLOG[:] = [x for x in HENDLOG if x['tf'] != TF]   # keep only the final pass's ends for this TF
    M = sorted(count(1) + count(-1), key=lambda m: m['t'])
    if getattr(W, 'CONV', False):
        import pagetime
        for m in M: m['t'] = pagetime.page_t(m['t'])
    CFG = dict(NESTP=NESTP, TF=TF, pivots=f"{os.environ.get('PK') or 'page Dow files'} ATR7, PIVFIX={os.environ.get('PIVFIX', '0')}", NB=W.NB, MAX=W.MAX, KA=KA, KB=KB, OV=OV, DR=DR, R2=R2, RT=RT, KD=KD, KDN=KDN, W3C=W3C, W3V=W3V,
               BX=BX, BIG=BIG, MAH=MAH, MAHF=MAHF, HEND=HEND, MB=MB, MB4=MB4, NBR=NBR, WK=WK, WKV=WKV, DBG=DBG, KR=KR, DRM=DRM, RV=RV, RVD=RVD, SB=SB, NE=NE, NEK=NEK, NEL=NEL, NEST=NEST, NESTAT=NESTAT, HTF=HTF)
    return M, CFG
def known(rows, now, BL):
    # pivots as known at `now`: each pivot's last row confirmed by then (r[4] = the open of the bar whose close makes it known,
    # so it is known once r[4] + BL <= now), kept strictly alternating (same as dwave does at the end)
    last = {}
    for r in rows:
        if r[4] + BL <= now: last[r[0]] = r
    A = []
    for r in sorted(last.values(), key=lambda r: r[2]):
        if A and A[-1][1] == r[1]:
            if (r[1] > 0 and r[3] > A[-1][3]) or (r[1] < 0 and r[3] < A[-1][3]): A[-1] = r
            continue
        A.append(r)
    return A
