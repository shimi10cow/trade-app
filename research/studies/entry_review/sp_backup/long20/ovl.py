# how many lower-TF wave ends are the same point as a higher-TF wave end (same extreme price)
import json, sys, os, subprocess
def run(tf, mx, nb):
    env = dict(os.environ, TF=tf, MAX=str(mx), NB=str(nb))
    subprocess.run(['python3', 'dwave.py'], env=env, stdout=subprocess.DEVNULL, check=True)
    f = {'W1': 'dwave_W1.json', 'D1': 'dwave.json', 'H4': 'dwave_H4.json'}[tf]
    return [m for m in json.load(open(f))['marks'] if m['txt'].isdigit()]
HOLD = (2008, 2015, 2020)
def ok(m):
    import pandas as pd; return pd.Timestamp(m['t'] * 60, unit='s').year not in HOLD
hi_tf, lo_tf = sys.argv[1], sys.argv[2]
HI = [m for m in run(hi_tf, 0.3, 3) if ok(m)]; hp = {round(m['p'], 5) for m in HI}
for mx, nb in [(0.3, 3), (0.6, 3), (1.0, 2), (99, 1)]:
    LO = [m for m in run(lo_tf, mx, nb) if ok(m)]
    same = sum(round(m['p'], 5) in hp for m in LO)
    print(f'{lo_tf} MAX={mx} NB={nb}: waves {len(LO)}  same as {hi_tf} {same} ({same/len(LO):.0%})  per {hi_tf} wave {len(LO)/len(HI):.1f}')
