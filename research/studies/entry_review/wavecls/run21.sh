#!/bin/bash
# 12/30 回し直し（あなた「一通り確認した上で 20 年回して」「フラグ立てようねって言ってたやつも全部立てといて」）。
# 決まりの標準（12/29 full20 と同じ）＋ CTREC=1（調整TL の決まりで止まった触れの記録）＋ TLUP=1（TL の格上げ、名前だけ）。その後の記録と表まで。
set -e; cd "$(dirname "$0")/.."; W=${WNAME:-full21}
STD="M15TL=0 E1DIAG=1 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 TLOG=1 LINESW=1 BOTRESET=1 NOBLOCK=1"
WONLY=1 WNAME=$W WEXTRA="$STD CTREC=1 TLUP=1${SYM:+ SYM=$SYM}${CTDIR:+ CTDIR=$CTDIR}" ./wavecls/runwide.sh   # 12/30 SYM（初期 EURUSD）、YRS で年を選べる、CTDIR（初期なし）
for s in labelwide h1ma w20feat fulltab h1state; do echo "== $s"; WNAME=$W python3 wavecls/$s.py > results/$W/_$s.log 2>&1; done
echo "== cuts"; WNAME=$W SYM=${SYM:-EURUSD} python3 wavecls/cuts.py   # 1/1 C1・C2 の印（外すのは後で CUT1・CUT2）
echo "== nextpost"; WNAME=$W python3 wavecls/nextpost.py
echo "== pullbacks"; for s in h1pbx h1pbx2 h1pbx3; do WNAME=$W PBXALL=1 python3 wavecls/$s.py > results/$W/_$s.log 2>&1; done
[ "${SYM:-EURUSD}" = EURUSD ] && { echo "== compare"; WNAME=$W python3 wavecls/cmp21.py; }   # full20 との比べはユーロドルだけ
