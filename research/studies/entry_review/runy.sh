one(){ v=$1; shift; python3 -W ignore long20/mkdowtl3.py 0.6 $v H1,H4,D1 1 "$@" >/dev/null; python3 -W ignore long20/tlretest2.py "$PWD/${v}_{}.json" "$PWD/${v}r_{}.json" 0.15 5 >/dev/null; python3 long20/tldedup.py "$PWD/${v}r_{}.json" "$PWD/${v}d_{}.json" >/dev/null; echo "$v $*: $(SNAP=1 python3 -W ignore long20/tleval5.py ${v}d_ptl.json ${v}d_ctl.json) | $(python3 pointjudge.py ${v}d_{}.json) | $(python3 spotjudge.py ${v}d_{}.json) | 引き直し16 $(python3 -W ignore long20/redraw_judge.py ${v}d | tail -1)"; }
one h4 2.0 0.2 1.2 0 0.003 1 3 3 10 0 3 &
one h5 2.0 0.2 1.2 0 0.003 1 3 3 10 0.5 3 &
one h6 2.0 0.2 1.2 0 0.003 1 3 3 10 0.5 4 &
wait
