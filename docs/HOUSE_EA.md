# トレードの家 EA（時刻で売買する 24 本）

- 本体 `mt5_ea/house/`：`rules.py`（24 本のルール）・`holidays_jpus.py`（祝日）・`house.py`（発注と決済）・`main_house.py`（起動）
- 今の EA（`mt5_ea/live/`）とは**別のプログラム**として同じ口座で動く。今の EA のファイルは 1 行も変えていない。マジック番号 790000〜
- 検証の元データは `research/trade-no-ie` ブランチの `research/studies/trade_no_ie/`

## 動き
- アプリの EA 設定 →「トレードの家」で、全体の稼働 / 停止、EA ごとの ON / OFF と倍率（資金の何倍か）。最初は全部 OFF。上の「自動売買」が停止ならこちらも入らない
- アプリの変更は、今の EA が 5 分ごとに読む設定ファイル（`EA_CONFIG_FILE`）を通して届く。今の EA が動いていないと変更が届かない
- 損切り 150pips（B 40pips、US100 5%）を注文と同時に入れる。1 回の負けが資金の 16% を超える注文は出さない
- 決めた時刻から 3 分（US100 は 15 分）を過ぎたら入らない。休場なら入らない
- 決済の時刻は注文のコメントにも書く。PC や EA が落ちても、立ち上げ直せば過ぎた分をすぐ決済する。停止中も決済は続ける

## 祝日
- 日本（祝日法）と米国（NYSE）のルールから毎年自動で計算。2010〜2040 年を `holidays` パッケージと照合して一致
- 週 1 回、内閣府の公式の表とも照合し、違えば公式に合わせて通知する（読めない時は計算のまま続ける）
- 米国の臨時休場などは、アプリの「祝日の手直し」で日付を足す・外す

## テスト
`HOUSE_BARS=<1 分足の parquet の場所> python -m mt5_ea.house.tests.test_house`（祝日・発注・先読みなし・模擬運転）

## デスクトップ（PC）への依頼（main に入れた後、デモ口座だけ）
1. 入れ替えの前に、デモと本番の設定ファイル・状態ファイル・送信待ち DB・`EA_*` の環境設定をコピーして保管する（main の控えは `backup/before-trade-no-ie-20261227`）
2. デモの起動・停止・見張りの仕組みに `py -m mt5_ea.house.main_house` を 1 つ足す。環境変数はデモの今の EA と同じ（`EA_MT5_PATH`・`EA_LIVE_LOGIN`・`EA_ACCOUNT_KIND=demo`・`EA_CONFIG_FILE`・GAS・Telegram）。次の 3 つだけ専用にする：`HOUSE_STATE_FILE`・`HOUSE_LOG_FILE`・`EA_OUTBOX_DB`
3. 二重に起動しないようにする
4. 起動後、ログに `house started` が出て、FX 9 ペアと US100 の足が取れることを確認する（アプリが OFF の間は注文は出ない）

本番口座では `HOUSE_ALLOW_LIVE=1` が無いと起動しない。
