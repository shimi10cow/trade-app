# 12/26 (user: その時点の数え): the buy/sell view counts as they could be known at a time `now` (JST minute).
# Pivots: only those confirmed by `now` (each at its position as known then). Higher TF: its own as-of-`now` count (so a lower TF is
# re-counted only once the higher TF's pullback is known to be over — 「分かってから振り直す」). Same rules as v2 (vcore.views).
import importlib.util, os, sys, io, json, contextlib
os.environ.setdefault('PK', '1.9'); os.environ.setdefault('PIVFIX', '1'); os.environ.setdefault('MAX', '1.5')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vcore
ARGV = list(sys.argv)
MODS = {}
def load(tf):
    if tf not in MODS:
        os.environ['TF'] = tf; sys.argv = ['x']
        sp = importlib.util.spec_from_file_location('dw_' + tf, os.path.join(HERE, 'dwave.py')); m = importlib.util.module_from_spec(sp)
        with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(m)
        MODS[tf] = m
    return MODS[tf]
ORDER = ['W1', 'D1', 'H4', 'H1']
def snapshot(now, upto='H1'):
    out = {}; hm = None
    for tf in ORDER:
        W = load(tf); A = vcore.known(W.ROWS, now, W.BL) if now is not None else W.A
        # the leg still running after the last confirmed pivot: its extreme so far (bars closed by `now`) as a provisional pivot, so
        # a new high/low that is already made counts at once (user: 「高値更新した時点で振り直す」), not when its pivot confirms later
        if A:
            T = W.d1t; i0 = T.searchsorted(A[-1][2], 'right'); i1 = T.searchsorted(now - W.BL, 'right')
            if i1 > i0:
                s = -A[-1][1]; seg = W.d1.iloc[i0:i1]
                j = int(seg.h.values.argmax()) if s > 0 else int(seg.l.values.argmin())
                px = float(seg.h.values[j] if s > 0 else seg.l.values[j])
                if s * (px - A[-1][3]) > 0: A = A + [[-1, s, int(T[i0 + j]), px, now - W.BL]]
        B = vcore.known(W.ROWSF, now, W.BL) if W.ROWSF else None
        HT = {'D1': 'W1', 'H4': 'D1', 'H1': 'H4'}.get(tf)
        if HT and tf in os.environ.get('HEND', '-').split(','):   # 1/1 A5: the higher TF's pivots as known at `now`
            HWm = load(HT); vcore.HTFW[tf] = (HWm, vcore.known(HWm.ROWS, now, HWm.BL) if now is not None else HWm.A)
        M, _ = vcore.views(W, A, hm, now, B); out[tf] = M; hm = M
        if tf == upto: break
    return out
if __name__ == '__main__' and len(ARGV) > 2 and ARGV[1] == '--json':
    import pandas as pd
    R = {}
    for a in ARGV[3:]:
        now = int((pd.Timestamp(a) - pd.Timestamp(0)) // pd.Timedelta('1min')); R[a] = snapshot(now)
    json.dump(R, open(ARGV[2], 'w'), ensure_ascii=False)
elif __name__ == '__main__':
    import pandas as pd, time
    t0 = time.time(); [load(tf) for tf in ORDER]; print('load', round(time.time() - t0, 1))
    now = int((pd.Timestamp(ARGV[1] if len(ARGV) > 1 else '2017-07-20 10:00') - pd.Timestamp(0)) // pd.Timedelta('1min'))
    t0 = time.time(); S = snapshot(now); print('snap', round(time.time() - t0, 1))
    d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%m-%d %H:%M')
    for tf in ORDER: print(tf, ' '.join(f"{d(m['t'])}{'買' if m['vw'] > 0 else '売'}{m['txt']}" for m in S[tf][-8:]))
# usage for tests: python3 vnow.py --json <out.json> <JST time> [<JST time> ...]
