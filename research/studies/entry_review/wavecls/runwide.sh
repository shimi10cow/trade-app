#!/bin/bash
# 12/26 (user: 母集団を広くして、絞りは印にする): candidates = place touched + M15 trigger only (WIDE), then WIDE + one standard filter at a time.
# WONLY=1 runs only the wide population.
# WNAME (default wide) = output folder, WEXTRA = env added to WIDE (12/26: wide_nt = M15TL=0).
# Output: results/<WNAME>/<name>.json (20 years, hold-out years left out; 2003 from the dev run because the data starts in May 2003).
cd "$(dirname "$0")/.."; W=${WNAME:-wide}; O=/tmp/claude-0/s/784052288241/scratchpad/$W; mkdir -p $O results/$W
WIDE="BR=1 BRF=0 H1S=0 R2=1 R4=1 TORI=2 HZ=2 DOORTOL=0.3 TWICE=4 TWX=0.3 TRIG=7 ZZ=0.5 TMG=0.1 DBP=0.3 NEWEP=1 STG=2 STGN=1 VIEW=any FX=2 LVFIX=1 CONFTF=1 TLRUN=3 TOUCH15=1 TRIGSAME=1 CTM15=0.1 CONFLO=1 TLAFTER=1 DBN=2 DBREV=1 DBDAYS=10 PHTR=1 TRDIR=1 $WEXTRA"   # 12/27 LVFIX=1, TLRUN=3 are the standard; lines = review/data (12/27 L2 standard: CONFDRAW=2 lines)
run() {  # name, extra env
  n=$1; shift
  for y in ${YRS:-dev 2004 2005 2006 2007 2009 2010 2011 2012 2013 2014 2016 2017 2018 2019 2021 2022 2023 2024 2025 2026}; do echo $y; done | \
    xargs -P ${WP:-4} -I{} sh -c "[ -n \"\$RESUME\" ] && [ -f $O/${n}_{}.json ] && grep -q 候補 $O/${n}_{}.log 2>/dev/null && exit 0; if [ {} = dev ]; then W=''; else W=\"WINS={}:\$(({}+1))\"; fi; env -i PATH=\$PATH HOME=\$HOME $WIDE $* \$W DUMP=$O/${n}_{}.json python3 cand_v7.py > $O/${n}_{}.log 2>&1"
  python3 - "$n" "$O" "$W" <<'PY'
import json, sys, glob, datetime
n, O, W = sys.argv[1:4]; yr = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC).year
E = []
for f in [g for g in glob.glob(f'{O}/{n}_*.json') if not g.endswith(('_skip.json', '_diag.json', '_ctx.json'))]:
    X = json.load(open(f)); E += [e for e in X if not f.endswith('_dev.json') or yr(e['te']) == 2003]
E = sorted({(e['t0'], e['te'], e['v']): e for e in E}.values(), key=lambda e: (e['te'], e['t0']))   # 12/29 NOBLOCK: several touches can share an entry bar; keep each
json.dump(E, open(f'results/{W}/{n}.json', 'w')); print(n, len(E))
C = []   # 12/30 CTREC=1: touches the correction-TL rule stopped that would have entered without it (record only)
for f in glob.glob(f'{O}/{n}_*_ctx.json'):
    C += [e for e in json.load(open(f)) if not f.endswith('_dev_ctx.json') or yr(e['te']) == 2003]
if C: C = sorted({(e['t0'], e['te'], e['v']): e for e in C}.values(), key=lambda e: (e['te'], e['t0'])); json.dump(C, open(f'results/{W}/{n}_ctx.json', 'w')); print(n, 'ctx', len(C))
PY
}
run wide
[ -n "$WONLY" ] && exit 0   # 12/26 WONLY=1: the wide population only (no one-filter variants)
run std BRF=1 H1S=1 FX=3 RUNW=9 RUNMAX=3.5 IMPX=3 CTR=5 OPP=1 LH=2 LHRUN=3 HZX=10
run BR BRF=1
run H1S H1S=1
run FX3 FX=3
run RUNW RUNW=9
run RUNMAX RUNMAX=3.5
run IMPX IMPX=3
run CTR CTR=5
run OPP OPP=1
run LH LH=2 LHRUN=3
run HZX HZX=10
