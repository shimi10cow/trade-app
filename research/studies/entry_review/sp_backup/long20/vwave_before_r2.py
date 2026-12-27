# 12/26 (user): buy-view and sell-view wave counts, each on its own (the same point can carry two numbers).
# View d (+1 buy / -1 sell): from an origin (the deepest point against d), each new record in d ends an odd wave and the deepest
# pullback before it ends the even wave. Merged (not counted): a record that is not clearly past the last one (KA ATR), and a
# pullback that comes back to the same place as the last counted pullback (KB ATR) — that is one correction, not two.
# The view ends when a close breaks its 押し安値 (D1/H4: the pullback just before the last record, Dow; W1: the last counted
# pullback, slower). Then a new origin is taken from the next lows (it moves while price makes new lows).
import os, sys, io, json, contextlib
os.environ.setdefault('PK', '')
sys.argv = ['x']
with contextlib.redirect_stdout(io.StringIO()): import dwave as W
TF = W.TF; KA = float(os.environ.get('KA', '0.5')); KB = float(os.environ.get('KB', '0.3'))
A = W.A; atr = W.atr; di = W.di
def count(d):
    out = []; org = None; rec = None; lo = None; corr = None; n = 1; dowref = None; prevlo = None; omark = None
    for p in A:
        if p[1] == -d:
            if org is None or d * (p[3] - org[3]) < 0:            # beyond the origin: new origin, count again
                if omark and n == 1: out.remove(omark)
                org = p; rec = None; lo = None; corr = None; n = 1; dowref = None
                omark = dict(t=p[2], p=p[3], txt='起点', vw=d); out.append(omark); continue
            if rec is None: continue
            lo = p if lo is None or d * (p[3] - lo[3]) < 0 else lo
            ref = (corr or org) if TF == 'W1' else (dowref or org)
            if d * (p[3] - ref[3]) < 0 and W.first_close_beyond(rec[2], p[2] + W.BL, ref[3], -d):
                out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d))   # the wave in progress ends here; the view is over
                org = p; rec = None; lo = None; corr = None; n = 1; dowref = None
                omark = dict(t=p[2], p=p[3], txt='起点', vw=d); out.append(omark)
            continue
        if rec is None: rec = p; continue
        if d * (p[3] - rec[3]) <= 0: continue                     # lower high inside the pullback
        a = atr[di(p[2])]
        if lo is not None: dowref = lo
        if lo is None or d * (p[3] - rec[3]) < KA * a or (TF == 'W1' and not W.is_wave(rec, lo, d)):
            rec = p; lo = None; continue                           # not clearly a new wave: same wave goes on
        if corr is not None and d * (lo[3] - corr[3]) < KB * a:
            # pullback back to the same place (or deeper) as the last one: one correction — move the even wave there
            for m in out[::-1]:
                if m['txt'] == str(n - 1) and m['vw'] == d: m.update(t=lo[2], p=lo[3]); break
            corr = lo; rec = p; lo = None; continue
        out.append(dict(t=rec[2], p=rec[3], txt=str(n), vw=d)); out.append(dict(t=lo[2], p=lo[3], txt=str(n + 1), vw=d))
        corr = lo; n += 2; rec = p; lo = None
    if rec is not None: out.append(dict(t=rec[2], p=rec[3], txt=str(n) + '（途中）', vw=d))
    return out
M = sorted(count(1) + count(-1), key=lambda m: m['t'])
json.dump(M, open(f'{W.SP}/long20/vwave_{TF}.json', 'w'), ensure_ascii=False)
print(TF, len(M), sum(m['vw'] > 0 for m in M), sum(m['vw'] < 0 for m in M))
