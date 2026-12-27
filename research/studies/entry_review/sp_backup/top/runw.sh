cnt(){ python3 - "$1" <<'P'
import json,numpy as np,sys
T=np.arange(17500000,25500000,6000)[::10]; out=[]
for tf in ('H1','H4','D1'):
    n=0
    for nm in ('ptl','ctl'):
        R=json.load(open(f'{sys.argv[1]}r_{nm}.json')).get(tf,[]); n+=np.mean([sum(1 for r in R if r[0]<=t<=r[1]) for t in T])
    out.append(f'{tf} {n:.1f}')
print(' 同時：'+' ・'.join(out))
P
}
run(){ name=$1; shift; python3 -W ignore long20/mkdowtl3.py 0.6 $name H1,H4,D1 1 "$@" | grep 外側 | tr "\n" " "; python3 -W ignore long20/$RT "$PWD/${name}_{}.json" "$PWD/${name}r_{}.json" 0.15 5 >/dev/null; echo "$name $RT $*: $(SNAP=1 python3 -W ignore long20/tleval5.py ${name}r_ptl.json ${name}r_ctl.json)$(cnt $name)"; }
RT=tlretest2.py
run ga 2.0 0.2 1.2 0 0.003 1 3 0 &
run gb 2.0 0.2 1.2 0 0.003 1 3 1 &
DED=1 run gc 2.0 0.2 1.2 0 0.003 1 3 1 &
wait
