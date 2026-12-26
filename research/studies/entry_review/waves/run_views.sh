#!/bin/bash
# Rebuild the wave counts (hindsight, v3) for W1 → D1 → H4 → H1, then check them against the frozen v3 (rules agreed with the
# user on 12/26). Any difference must be on purpose: then update DECISION_TREE.md and the v3 files together.
set -e
cd "$(dirname "$0")"
for tf in W1 D1 H4 H1; do TF=$tf python3 vwave.py; done
python3 regress.py
