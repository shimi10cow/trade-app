#!/bin/bash
# 1/1 全部回し（あなた「今挙げた通貨とこれまでの通貨を全部、時間かけて回しておいて。帰ってきた時には全部データが揃っている状態に」）。
# 入り：20 年の標準（run21 と同じ WIDE＋STD＋CTREC・TLUP・CTDIR）に、決めた旗 CT1NEW・HZREC・RECX・TLDIR を足す。
# 数え（labelwide など）：決めた数え（D1・H4・H1 に新しい決まり＋PEND）＋ A5（HEND）。
# 使い方：SYM=AUDCHF WNAME=ach22 YRS="2019 2020 ..." wavecls/run22.sh
set -e; cd "$(dirname "$0")/.."; W=${WNAME:?}
STD="M15TL=0 E1DIAG=1 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 TLOG=1 LINESW=1 BOTRESET=1 NOBLOCK=1"
[ "${PHASE:-0}" != 2 ] && WONLY=1 WNAME=$W WEXTRA="$STD CTREC=1 TLUP=1 CTDIR=1 CT1NEW=1 HZREC=1 RECX=1 TLDIR=1 SYM=$SYM" ./wavecls/runwide.sh
[ "${PHASE:-0}" = 1 ] && { echo "phase 1 done $SYM $W"; exit 0; }   # PHASE=1: 入りだけ、PHASE=2: その後だけ
T3=D1,H4,H1
export SYM NESTP=$T3 MBTF=$T3 MB4=7 MB4TF=$T3 NBR=$T3 KDN=$T3 KDTF=W1,D1,H4,H1 WK=2 WKTF=$T3 WKV=2 PEND=$T3 HEND=$T3
for s in labelwide h1ma w20feat fulltab h1state; do echo "== $s"; WNAME=$W python3 wavecls/$s.py > results/$W/_$s.log 2>&1; done
echo "== cuts"; WNAME=$W python3 wavecls/cuts.py
echo "== nextpost"; WNAME=$W python3 wavecls/nextpost.py
echo "== pullbacks"; for s in h1pbx h1pbx2 h1pbx3; do WNAME=$W PBXALL=1 python3 wavecls/$s.py > results/$W/_$s.log 2>&1; done
echo "done $SYM $W"
