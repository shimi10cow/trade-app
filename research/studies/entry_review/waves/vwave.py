# 12/26 (user): buy-view and sell-view wave counts, each on its own (the same point can carry two numbers).
# View d (+1 buy / -1 sell): from an origin (the deepest point against d), each new record in d ends an odd wave and the deepest
# pullback before it ends the even wave. Merged (not counted): a record that is not clearly past the last one (KA ATR), and a
# pullback that comes back to the same place as the last counted pullback (KB ATR) — that is one correction, not two.
# The view ends when a close breaks its 押し安値 (D1/H4: the pullback just before the last record, Dow; W1: the last counted
# pullback, slower). Then a new origin is taken from the next lows (it moves while price makes new lows).
import os, sys, io, json, contextlib
os.environ.setdefault('PK', '1.9'); os.environ.setdefault('PIVFIX', '1')   # 12/26 v3: points computed here with the same-bar fix (pivfix.py)
os.environ.setdefault('MAX', '1.5')   # 12/26 (user W1 2025: 1=04-21, 2=05-12): the W1 pullback only has to come within 1.5 ATR of MA20 (dwave's own 0.7 kept)
sys.argv = ['x']
with contextlib.redirect_stdout(io.StringIO()): import dwave as W
import vcore, paths
HTF = {'D1': 'W1', 'H4': 'D1', 'H1': 'H4'}.get(W.TF)
hm = json.load(open(f'{paths.OUT}/vwave_{HTF}.json')) if HTF else None
M, CFG = vcore.views(W, W.A, hm, None, W.AF)
TF = W.TF
json.dump(M, open(f'{paths.OUT}/vwave_{TF}.json', 'w'), ensure_ascii=False)
print(TF, len(M), sum(m['vw'] > 0 for m in M), sum(m['vw'] < 0 for m in M))
# 12/26 (user: 「ルール漏れがないように徹底」): write the effective settings of this run, so a run can be checked against v2
json.dump(CFG, open(f'{paths.OUT}/vwave_cfg_{TF}.json', 'w'), ensure_ascii=False)
