# 作業用フォルダの控え（12/27）

このコンテナの作業用フォルダ（`/tmp/claude-0/s/784052288241/scratchpad`、リンク `/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad`）は、コンテナが消えると無くなる。
台本は、この場所を名前で読む。なので、ここに控えを置いておく。

| フォルダ | 中身 |
|---|---|
| `long20/` | cand_v1〜v7・hz2・envtype・viewline などの台本と、小さい json（3 MB 未満） |
| `top/` | 作業用フォルダ直下の台本（mkfull・mkrand・mkl2 の元・tnow2.js など） |
| `review/` | 振り返りページ（index.html ほか）と `data/`（check・ptl/ctl＝標準の線 6_confdraw2・dow_*） |
| `small/` | db10（描いた物）・save_user_1225・cls |
| `wide_e1d/`, `wide_e1f/` | E1 の記録（*_diag.json・*_skip.json） |

入っていないもの：価格データ `EURUSD_long_server.pkl`（69 MB）。リポジトリの `EURUSD_m1_M5.csv.gz` から `long20/mk_long_server.py` で作り直せる。

## 元に戻す（新しいコンテナで）
```bash
SP=/tmp/claude-0/s/784052288241/scratchpad; B=research/studies/entry_review/sp_backup
mkdir -p $SP/long20 $SP/review/data && cp $B/long20/* $SP/long20/ && cp $B/top/* $SP/ && cp -r $B/review/* $SP/review/ && cp -r $B/small/* $SP/
for w in wide_e1d wide_e1f; do mkdir -p $SP/$w && cp $B/$w/* $SP/$w/; done
mkdir -p /tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9 && ln -sfn $SP /tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad
(cd $SP && python3 long20/mk_long_server.py EURUSD_long_server.pkl)
cp research/studies/entry_review/cand_v7.py $SP/long20/cand_v7.py
```

## 12/30 AUDUSD（旗 SYM=AUDUSD）
- 価格：`git show origin/backup/before-clock-merge-20261227:research/data/AUDUSD2003.M5.zip` を解凍し、`SRC=<csv> python3 mk_long_server.py $SP/AUDUSD_long_server.pkl`（中身は 2009-10〜、UTC）。
- ダウの点：`SYM=AUDUSD python3 mkdow_review.py D1 H4 H1 M15`。線：`tlre/mklines.sh AUDUSD <出力先>` の `ld_{ptl,ctl}.json` を `review/data/{ptl,ctl}_AUDUSD.json` に。控えは `review/data/*_AUDUSD*.json`。
- 回す：`SYM=AUDUSD WNAME=aud21 YRS="2010 2012 2013 2014 2015 2016 2018 2019 2020 2021 2022 2024 2025 2026" wavecls/run21.sh`。

## 12/30 EURJPY（旗 SYM=EURJPY）
- 価格：`git show origin/backup/before-clock-merge-20261227:EURJPY2003.M5.zip` を解凍し、`SRC=<csv> python3 mk_long_server.py $SP/EURJPY_long_server.pkl`（中身は 2003-08〜2026-10、UTC）。
- ダウの点：`SYM=EURJPY python3 mkdow_review.py D1 H4 H1 M15`。線：`tlre/mklines.sh EURJPY <出力先>`（ダウの点を作り終えてから）の `ld_{ptl,ctl}.json` を `review/data/{ptl,ctl}_EURJPY.json` に。控えは `review/data/*_EURJPY*.json`。
- 回す：`SYM=EURJPY WNAME=ej21 CTDIR=1 YRS="2004 2005 2007 2008 2009 2010 2011 2012 2014 2015 2016 2017 2018 2020 2021 2022 2023 2024 2025 2026" wavecls/run21.sh`（取っておく年 2006・2013・2019）。

## 12/30 USDJPY（旗 SYM=USDJPY）
- 価格：`git show origin/backup/before-clock-merge-20261227:USDJPY_m1_M5.csv.gz`（ユーロドルと同じ形式、UTC、2003-05〜2026-10）を `SRC=<gz> python3 mk_long_server.py $SP/USDJPY_long_server.pkl`。
- ダウの点・線：EURJPY と同じ（ダウの点を作り終えてから線）。
- 回す：`SYM=USDJPY WNAME=uj21 CTDIR=1 YRS="2004 2005 2006 2008 2009 2010 2011 2012 2013 2015 2016 2017 2018 2019 2020 2022 2023 2024 2025 2026" wavecls/run21.sh`（取っておく年 2007・2014・2021）。

## 12/30 CADJPY（旗 SYM=CADJPY）
- 価格：`git show origin/backup/before-clock-merge-20261227:CADJPY2003.M5.zip`（ForexTester、UTC、中身は 2005-07〜）を `SRC=<csv> python3 mk_long_server.py $SP/CADJPY_long_server.pkl`。ダウの点・線は EURJPY と同じ。
- 回す：`SYM=CADJPY WNAME=cj21 CTDIR=1 YRS="2006 2007 2008 2009 2011 2012 2013 2014 2015 2017 2018 2019 2020 2021 2023 2024 2025 2026" wavecls/run21.sh`（取っておく年 2010・2016・2022）。

## 12/30 USDCAD（旗 SYM=USDCAD）
- 価格：`git show origin/backup/before-clock-merge-20261227:USDCAD2003.M5.zip`（ForexTester、UTC、2003-08〜）を `SRC=<csv> python3 mk_long_server.py $SP/USDCAD_long_server.pkl`。ダウの点・線は EURJPY と同じ。
- 回す：`SYM=USDCAD WNAME=uc21 CTDIR=1 YRS="2004 2006 2007 2008 2009 2010 2011 2013 2014 2015 2016 2017 2019 2020 2021 2022 2023 2024 2025 2026" wavecls/run21.sh`（取っておく年 2005・2012・2018）。

## 12/30 AUDJPY（旗 SYM=AUDJPY）
- 価格：`git show origin/backup/before-clock-merge-20261227:research/data/AUDJPY2003.M5.zip`（ForexTester、UTC、2003-12〜、XM より値段が約 0.013 円高い）を `SRC=<csv> python3 mk_long_server.py $SP/AUDJPY_long_server.pkl`。ダウの点・線は EURJPY と同じ。
- 回す：`SYM=AUDJPY WNAME=aj21 CTDIR=1 YRS="2005 2006 2007 2008 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2025 2026" wavecls/run21.sh`（取っておく年 2004・2009・2024）。

## 12/30 GBPUSD（旗 SYM=GBPUSD）
- 価格：`git show origin/backup/before-clock-merge-20261227:GBPUSD2003.M5.zip`（ForexTester、UTC、2003-05〜）を `SRC=<csv> python3 mk_long_server.py $SP/GBPUSD_long_server.pkl`。ダウの点・線は EURJPY と同じ。
- 回す：`SYM=GBPUSD WNAME=gu21 CTDIR=1 YRS="2004 2005 2006 2007 2008 2009 2011 2012 2013 2014 2015 2017 2018 2019 2020 2021 2023 2024 2025 2026" wavecls/run21.sh`（取っておく年 2010・2016・2022）。

## 12/30 GBPJPY（旗 SYM=GBPJPY）
- 価格：`git show origin/backup/before-clock-merge-20261227:research/datasets/raw/new/GBPJPY2003.M5.zip`（ForexTester、UTC、2003-08〜）を `SRC=<csv> python3 mk_long_server.py $SP/GBPJPY_long_server.pkl`。ダウの点・線は EURJPY と同じ。
- 回す：`SYM=GBPJPY WNAME=gj21 CTDIR=1 YRS="2004 2006 2007 2008 2009 2010 2011 2013 2014 2015 2016 2017 2019 2020 2021 2022 2023 2024 2025 2026" wavecls/run21.sh`（取っておく年 2005・2012・2018）。

## 12/31 USDCHF（旗 SYM=USDCHF）
- 価格：`git show origin/backup/before-clock-merge-20261227:USDCHF2003.M5.zip`（ForexTester、UTC、2003-05〜2026-10）を解凍し、`SRC=<csv> python3 mk_long_server.py $SP/USDCHF_long_server.pkl`（entry_review 直下の mk_long_server.py。long20/ の方はユーロドル専用なので使わない）。
- ダウの点：`SYM=USDCHF python3 mkdow_review.py D1 H4 H1 M15`。線：`sp_backup/tlre/mklines.sh USDCHF $SP/uchf` の `ld_{ptl,ctl}.json` を `review/data/{ptl,ctl}_USDCHF.json` に。

## 12/31 CHFJPY（旗 SYM=CHFJPY）
- 価格：`git show origin/backup/before-clock-merge-20261227:CHFJPY2003.M5.zip`（ForexTester、UTC、2003-08〜2026-10）を解凍し、`SRC=<csv> python3 mk_long_server.py $SP/CHFJPY_long_server.pkl`。ダウの点・線は USDCHF と同じ（出力先 $SP/cjpy）。

## 12/31 BTCUSD の土日入り（旗 WKND=1）、US500・JP225（XM 15 分足）
- BTCUSD：`WKND=1 SYM=BTCUSD python3 mkdow_review.py D1 H4 H1 M15`、`WKND=1 bash sp_backup/tlre/mklines.sh BTCUSD $SP/btcw`、回し `SYM=BTCUSD WNAME=bt21w CTDIR=1 YRS="2018 2019 2021 2022 2023 2025 2026" wavecls/run21.sh`。線の 3 本（mkdowtl3・tlretest2・tldedup）の控えは `sp_backup/tlre/`。
- US500・JP225：`git show origin/data/index-bars:research/data/index_bars/<SYM>_M15.csv.gz` を `python3 mk_xm_m15.py <gz> $SP/<SYM>_long_server.pkl`。点・線は他と同じ。回し `WNAME=us21`（YRS 2017 2018 2020 2021 2022 2024 2025 2026）、`WNAME=jp21`（YRS 2017 2018 2019 2021 2022 2023 2025 2026）。
