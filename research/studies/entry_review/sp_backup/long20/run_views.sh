#!/bin/bash
# 12/26: the one way to rebuild the buy/sell view counts. Order matters: D1 reads W1 (NEST), H4 reads D1.
# Then the regression check against the frozen v1 (rules agreed with the user on 12/26). Any difference must be on purpose.
set -e
cd /tmp/claude-0/s/784052288241/scratchpad/long20
for tf in W1 D1 H4 H1; do TF=$tf python3 vwave.py; done
python3 regress.py
