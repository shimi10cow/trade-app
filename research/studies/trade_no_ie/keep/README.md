# 保管の中身
- 親フォルダ：結果（md / csv / html）。まず ea_24_summary.md（ルール）、long_run_2011_2026.md（長期）、compare_my_ea_vs_new.md（自分のEAとの比較）
- code/：計算に使った全スクリプト。主なもの long.py（24個の長期エンジン）、mk_mae.py（途中の逆行）、slt.py（損切り）、ev.py・ff3.py（指標）、feat.py（負けの共通点）、mtm.py・mtmsl.py（含み損込みDD）、ubrun2.py（自分のEAの流し直し）、ubcmp.py・ubmtm.py（比較）
- middle/：途中の計算結果（pickle）
- events/ff_calendar.csv.gz：経済指標の一覧（時刻は当てにならないので日付だけ使用）
- prices/：長期検証に使った価格（UTC、XM＋足りない所はOANDA）
- 自分のEAに使ったXMの15分足は、このリポジトリの data/broker-bars と data/index-bars の research/data/index_bars/ にある
