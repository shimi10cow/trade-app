# 12/31 datachk_aud: あなた「AUDUSD の 2022 年以降のデータを、ブローカーの足と突き合わせて。全部じゃなくていいから、数ヶ月を 3 か所見て」
#  研究の 5 分足（SP/<SYM>_long_server.pkl、サーバー時間）を 15 分足にして、ブローカーの 15 分足（origin/data/broker-bars:research/data/index_bars/<SYM>_M15.csv.gz）と比べる。
#  3 か所：2022-04〜06・2024-04〜06・2025-07〜09（取ってある年 2023 は見ない）。比べとしてユーロドルも同じ所を見る。
#  時間を −120〜+120 分ずらして一番合うずれ、終値の差（pips、中央・95%）、2 pips 以内の足の割合、足の抜け。
import sys, pandas as pd, numpy as np
S = sys.argv[1]
W = [('2022-04-01', '2022-07-01'), ('2024-04-01', '2024-07-01'), ('2025-07-01', '2025-10-01')]
print('| 通貨 | 期間 | 一番合うずれ（分） | 終値の差 中央（pips） | 95%（pips） | 2 pips 以内 | 研究の足の数 | ブローカーの足の数 | 研究にない足 |')
print('|---|---|---|---|---|---|---|---|---|')
for sym, f in (('AUDUSD', 'au_m15.csv.gz'), ('EURUSD', 'eu_m15.csv.gz')):
    m = pd.read_pickle(f'/tmp/claude-0/s/784052288241/scratchpad/{sym}_long_server.pkl')
    q = m.resample('15min').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    b = pd.read_csv(f'{S}/{f}', parse_dates=['time']).set_index('time')
    for a, z in W:
        bb = b.loc[a:z]; best = None
        for sh in range(-120, 121, 15):
            qq = q.copy(); qq.index = qq.index + pd.Timedelta(minutes=sh); qq = qq.loc[a:z]
            j = bb.join(qq, how='inner')
            if len(j) < 100: continue
            d = (j['close'] - j['c']).abs() * 1e4
            if best is None or d.median() < best[1]: best = (sh, d.median(), d.quantile(.95), (d <= 2).mean(), len(qq), len(bb), len(bb.index.difference(qq.index)))
        print(f'| {sym} | {a[:7]}〜{z[:7]} | {best[0]:+d} | {best[1]:.2f} | {best[2]:.2f} | {100*best[3]:.0f}% | {best[4]} | {best[5]} | {best[6]} |')
