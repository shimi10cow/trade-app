# デスクトップ（自宅 PC）への依頼：2026-12-27 XM の 1 分足・15 分足を書き出す（研究用、注文はしない）

前回（11/17）の `export_index_bars` と同じ流れ。違うのは、1 分足があることと、スプレッドも保存すること。

| 足 | 銘柄 | 期間 |
|---|---|---|
| 1 分足 | USDJPY | 2011 年から（XM に残っている所まで） |
| 1 分足 | EURUSD・USDCHF・US100 | 2024 年 10 月から |
| 15 分足 | USDJPY・EURUSD・GBPUSD・AUDUSD・USDCHF・EURJPY・GBPJPY・EURGBP・EURAUD・US100 | 2011 年から |

## 守ること

- **動いている EA は止めない。EA が使っているフォルダ（`EA261024\trade-app`）のブランチも切り替えない**。下の手順は別のフォルダで行う
- MT5 で口座を切り替えない・注文しない。書き出しツールは読むだけ
- できるだけ**市場が閉まっている間**に行う。相場が動いている時間に EA のログに遅れやエラーが出たら、書き出しを Ctrl+C で止めて報告する（もう一度実行すれば続きから始まる）
- 設定の変更や MT5 の再起動が必要になったら、行う前にユーザーに確認する

## 手順

1. 別のフォルダに取ってくる（PowerShell）
   ```powershell
   cd $env:USERPROFILE\Documents
   git clone --depth 1 --branch tools/m1-export https://github.com/shimi10cow/trade-app xm_export
   cd xm_export
   ```
2. 確認だけ行う（何も書き出さない）。まずデモの EA 用 MT5 で：
   ```powershell
   python -m mt5_ea.tools.export_xm_bars --path "C:\Program Files\XMTrading MT5\terminal64.exe" --check
   ```
   - `python` で `MetaTrader5` が見つからない時は、EA を動かしている Python を使う（前回は `py`）
   - `symbols:` の名前に `#` が付いていれば KIWAMI、付いていなければスタンダードの銘柄。**付いていなければ、ここで止めてユーザーに伝える**（スプレッドが違うため、どちらで取るか決めてもらう）
   - `WARNING: 'Max bars in chart'` が出たら、「チャートの最大バー数」が Unlimited になっていない。ユーザーに確認してから直す
3. 書き出す
   ```powershell
   python -m mt5_ea.tools.export_xm_bars --path "C:\Program Files\XMTrading MT5\terminal64.exe"
   ```
   - 新しい月から古い月へ順に読み、3 期間続けて空なら、そこで履歴は終わりとみなして次の銘柄へ進む
   - 最後の `SUMMARY` に、銘柄ごとの本数と一番古い日時が出る
4. 出来上がりを確かめる：直近の月・年が空（`bars: 0`）になっていないこと。空なら、もう一度実行する
5. 新しいブランチに入れてプッシュ（`main` には入れない）
   ```powershell
   git checkout -b data/xm-bars
   git add research/data/xm_bars
   git commit -m "Add XM M1 and M15 bars with spread"
   git push -u origin data/xm-bars
   ```
   大きすぎて失敗したら、1 分足と 15 分足でコミットを分けて、1 つずつプッシュする

## 終わったら報告すること

- `SUMMARY` の表（特に **USDJPY の 1 分足がいつから取れたか**）
- 銘柄名に `#` が付いていたか、空だった期間、エラー
