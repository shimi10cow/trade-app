# 12/26 (user: 波の何番で入ると良いか): every standard-rule candidate (STD_ENV, cand_v7) gets the wave count AS KNOWN AT ITS ENTRY
# (vnow.snapshot: known pivots + the running leg), per TF, for its own view and the opposite view. Hindsight is never used for the label,
# so a trade that aimed at wave 3 and failed stays in the 「3 を狙う」 box.
import json, os, sys, re, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
E = json.load(open(os.path.join(HERE, '..', 'results', 'cls_cands.json')))
num = lambda s: int(re.match(r'\d+', unicodedata.normalize('NFKC', s)).group()) if re.match(r'\d+', unicodedata.normalize('NFKC', s)) else None
def state(M, v, te):
    # the view's state at the entry: 推進 n (wave n running) or 押し n (pullback n running, aiming n+1); None if the view has no count
    run = [m for m in M if m['vw'] == v and '途中' in m['txt'] and m['t'] <= te]
    pb = [m for m in M if m['vw'] == v and 'なら' in m['txt'] and m['t'] <= te]
    org = [m for m in M if m['vw'] == v and m['txt'] == '起点' and m['t'] <= te]
    if not run: return None
    n = num(run[-1]['txt'])
    st = ('押し', n + 1) if pb and pb[-1]['t'] >= run[-1]['t'] else ('推進', n)
    return dict(ph=st[0], n=st[1], org=org[-1]['t'] if org else None, org_p=org[-1]['p'] if org else None)
out = []
for k, e in enumerate(E):
    te = e['te']; now = te if pagetime.usdst(te) else te - 60       # the candidate's times are Japan (page) time; vnow wants the internal minute
    S = vnow.snapshot(now)
    lab = {tf: dict(own=state(M, e['v'], te), opp=state(M, -e['v'], te)) for tf, M in S.items()}
    out.append(dict(te=te, v=e['v'], mfe=e['mfe'], R=e['R'], Ra4=e['Ra4'], line=e['line'], trig=e['trig'], lab=lab))
    if k % 100 == 0: print(k, file=sys.stderr)
json.dump(out, open(os.path.join(HERE, '..', 'results', 'cls_labels.json'), 'w'), ensure_ascii=False); print(len(out))
