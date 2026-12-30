#!/bin/bash
# 12/30 lines for SYM with the standard recipe (cd5d = L2): mkdowtl3 → tlretest2 → tldedup. args: SYM outdir
set -e; cd /tmp/claude-0/s/784052288241/scratchpad/tlre; n=$2/l
SYM=$1 python3 -W ignore mkdowtl3.py 0.6 $n M15,H1,H4,D1 1 2.0 0.2 1.2 0 0.003 1 3 3 10 0.5 0 0 2 > $2/mk.log 2>&1
SYM=$1 python3 -W ignore tlretest2.py "${n}_{}.json" "${n}r_{}.json" 0.15 5 > $2/re.log 2>&1
SYM=$1 python3 -W ignore tldedup.py "${n}r_{}.json" "${n}d_{}.json" > $2/dd.log 2>&1
echo done $1
