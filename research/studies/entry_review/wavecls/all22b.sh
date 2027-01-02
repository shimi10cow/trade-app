#!/bin/bash
# 1/1 all22.sh の写し：後処理を 3 つまで並べる（labelwide が 1 銘柄 1 時間かかり、4 コアのうち 3 つが空いていたため）。SKIP="EURUSD" で飛ばす。
# 1/1 全部回しの順番（あなた「今挙げた通貨とこれまでの通貨を全部回しておいて」）。2 列で回す：
#  列 A＝これまでの 15 銘柄（データ・ダウの点・線はもうある）、列 B＝新しい 16 銘柄（データ → ダウの点 → 線 → 回し）。
#  1 銘柄が終わるごとに results/<名前>/ を commit・push（コンテナが消えても結果が残るように）。使い方：bash wavecls/all22.sh A|B|dry
export RESUME=1 LWPART=500   # 1/2 LWPART=500：後処理 labelwide を 500 件ずつ保存、再起動でも続きから。1/1 コンテナが再起動しても、終わった年は飛ばして続きから
cd "$(dirname "$0")/.."; ER=$PWD; SP=/tmp/claude-0/s/784052288241/scratchpad; IB=/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/ib
yrs() { a=$1; b=$2; shift 2; for y in $(seq $a $b); do case " $* " in *" $y "*) ;; *) printf "%s " $y;; esac; done; }   # 年 a..b から取っておく年を抜く
A=(
 "EURUSD eu22 dev $(yrs 2004 2026 2008 2015 2020)"
 "AUDUSD au22 $(yrs 2010 2026 2011 2017 2023)"
 "EURJPY ej22 $(yrs 2004 2026 2006 2013 2019)"
 "USDJPY uj22 $(yrs 2004 2026 2007 2014 2021)"
 "CADJPY cj22 $(yrs 2006 2026 2010 2016 2022)"
 "USDCAD uc22 $(yrs 2004 2026 2005 2012 2018)"
 "AUDJPY aj22 $(yrs 2005 2026 2004 2009 2024)"
 "GBPUSD gu22 $(yrs 2004 2026 2010 2016 2022)"
 "GBPJPY gj22 $(yrs 2004 2026 2005 2012 2018)"
 "USDCHF uf22 $(yrs 2004 2026 2011 2017 2023)"
 "CHFJPY cf22 $(yrs 2004 2026 2008 2014 2020)"
 "GOLD go22 dev $(yrs 2004 2026 2009 2016 2022)"
 "BTCUSD bt22 $(yrs 2018 2026 2020 2024)"
 "US500 us22 $(yrs 2017 2026 2019 2023)"
 "JP225 jp22 $(yrs 2017 2026 2020 2024)"
)
X="AUDCHF AUDNZD EURAUD EURNZD GBPAUD GBPNZD NZDCAD NZDCHF NZDJPY NZDUSD GBPCAD GBPCHF CADCHF"
B=("SILVER ag22 dev $(yrs 2004 2026 2008 2014 2021)" "OIL oil22 $(yrs 2018 2026)" "AUDCAD audcad22 $(yrs 2020 2026)")
for s in $X; do B+=("$s $(echo $s | tr A-Z a-z)22 $(yrs 2019 2026)"); done
# 1/2 あなた「裏で他の通貨を回して（表の作業に影響しない範囲で）」：XFIRST=1 でクロス 13 を先に（短い順に早く使える）。WP＝入りを探す年を同時にいくつ（runwide、初期 4）。
[ -n "$XFIRST" ] && B=("${B[@]:3}" "${B[@]:0:3}")
prep() {   # 新しい銘柄：データ（サーバー時間の pkl）→ ダウの点 → 線
  s=$1; [ -f $SP/review/data/ptl_$s.json ] && return 0
  case $s in
    SILVER) SRC=$( [ -f $IB/xag/XAGUSD2003.M15.csv ] && echo $IB/xag/XAGUSD2003.M15.csv || echo $IB/XAGUSD2003.M15.csv ) python3 mk_long_server.py $SP/${s}_long_server.pkl;;
    OIL) FROM=2017-06-01 python3 mk_xm_m15.py $IB/OIL_M15.csv.gz $SP/${s}_long_server.pkl;;
    AUDCAD) FROM=2020-01-01 python3 mk_xm_m15.py $IB/${s}_M15.csv.gz $SP/${s}_long_server.pkl;;
    *) FROM=2019-01-01 python3 mk_xm_m15.py $IB/${s}_M15.csv.gz $SP/${s}_long_server.pkl;;
  esac
  SYM=$s python3 mkdow_review.py D1 H4 H1 M15 > /dev/null
  mkdir -p $SP/ln_$s && bash sp_backup/tlre/mklines.sh $s $SP/ln_$s && cp $SP/ln_$s/ld_ptl.json $SP/review/data/ptl_$s.json && cp $SP/ln_$s/ld_ctl.json $SP/review/data/ctl_$s.json
}
save() { (cd /home/user/trade-app && flock /tmp/all22.lock sh -c "git add research/studies/entry_review/results/$1 && git commit -qm 'Run $2 ($1): 20-year flags CT1NEW HZREC RECX TLDIR, count with HEND

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01B3q3Dxy7Pk6yiehxA4dTvC' && git pull -q --rebase origin main && git push -q origin main && git push -q origin main:feat/batch-20261107" || echo "save failed $1"); }
go() {
  set -- $1; s=$1; w=$2; shift 2
  case " $SKIP " in *" $s "*) echo "skip $s (SKIP)"; return;; esac
  [ "$MODE" = dry ] && { echo "$s → $w 年: $*"; return; }
  [ -f results/$w/h1pbx3.json ] && { echo "skip $s (done)"; return; }
  echo "$(date +%H:%M) start $s"; [ "$Q" = B ] && { prep $s || { echo "prep failed $s"; return; }; }
  # 入り（4 つ並べて）を前の銘柄の後処理（1 つ）と重ねる
  PHASE=1 SYM=$s WNAME=$w YRS="$*" ./wavecls/run22.sh > /tmp/all22_$w.log 2>&1 || { echo "run failed $s (log /tmp/all22_$w.log)"; return; }
  while [ $(jobs -rp | wc -l) -ge ${NPOST:-3} ]; do sleep 30; done   # 後処理（1 コアずつ）を 3 つまで並べる
  ( PHASE=2 SYM=$s WNAME=$w ./wavecls/run22.sh >> /tmp/all22_$w.log 2>&1 && save $w $s && echo "$(date +%H:%M) end $s" || echo "post failed $s (log /tmp/all22_$w.log)" ) &
}
Q=$1; MODE=$1
if [ "$1" = dry ]; then echo "== A"; for x in "${A[@]}"; do go "$x"; done; echo "== B"; for x in "${B[@]}"; do go "$x"; done; exit; fi
[ "$1" = A ] && { for x in "${A[@]}"; do go "$x"; done; wait; }
[ "$1" = B ] && { for x in "${B[@]}"; do go "$x"; done; wait; }
echo "all done $1"
