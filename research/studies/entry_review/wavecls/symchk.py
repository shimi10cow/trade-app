# 12/30 あなた「AUDUSD で一回フルで回して、ロジックも改めて確認して問題ないことを見て」→ 回した結果の確かめ（読むだけ）→ results/<WNAME>/symchk.md
#  ① 入った値（px）＝ te で終わる M15 の終値か、5 分足から別に作り直して比べる  ② mfe・止まった時刻を、決まり（損切り＝sl、30 日、両方触れたら損切り）通り作り直して比べる
#  ③ 損切りの向き・R>0  ④ 根拠の線の値（lv）と入った値の離れ（ATR4）  ⑤ 時間帯・曜日の分かれ方（時間のずれがあれば出る） ⑥ 年ごとの件数（残す年が無いこと）
#  ⑦ 線の種類・きっかけ・波の分かれ方を EURUSD（full21）と並べる
import json, os, sys, collections, datetime, numpy as np, pandas as pd
SP = '/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0, SP); from rvlib import server_to_jst_min
ER = '/home/user/trade-app/research/studies/entry_review'; SYM = os.environ.get('SYM', 'AUDUSD'); W = os.environ.get('WNAME', 'aud21'); R = f'{ER}/results/{W}'
HOLD = [int(x) for x in os.environ.get('HOLD', '2011,2017,2023').split(',')]
A = json.load(open(f'{R}/all.json')); B = json.load(open(f'{ER}/results/full21/all.json'))
m = pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); X = m.resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
J = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index)) + 15); H, L, C = X.h.values, X.l.values, X.c.values
out = [f'# {SYM} の回した結果の確かめ（{W}、{len(A)} 件）', '']
bad = collections.Counter(); ex = []
for e in A:
    v = e['v']; ie = J.searchsorted(e['te'], 'right') - 1
    if J[ie] != e['te']: bad['te が M15 の終わりと合わない'] += 1
    if abs(C[ie] - e['px']) > 1e-9: bad['px が M15 の終値と違う'] += 1
    if not (e['R'] > 0 and v * (e['px'] - e['sl']) > 0): bad['損切りの向き'] += 1
    end = J.searchsorted(e['te'] + 30 * 1440, 'right'); mfe = 0.0; hit = None
    for i in range(ie + 1, min(end, len(J))):
        if v * ((L[i] if v > 0 else H[i]) - e['sl']) <= 0: hit = int(J[i]); break
        mfe = max(mfe, v * ((H[i] if v > 0 else L[i]) - e['px']) / e['R'])
    if abs(mfe - e['mfe']) > 1e-6: bad['mfe が作り直しと違う'] += 1; ex.append((e['te'], mfe, e['mfe']))
    if hit != e['stop']: bad['止まった時刻が違う'] += 1
out += ['## ①〜③ 作り直して比べた', '', f'{len(A)} 件のうち、合わなかった数：' + ('なし（全部合う）' if not bad else '、'.join(f'{k} {n}' for k, n in bad.items())), '']
if ex: out += [f'例：{ex[:3]}', '']
fy = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC)
r2 = lambda g: f"{round(100 * sum(x['mfe'] >= 2 for x in g) / len(g))}%（{len(g)}）" if g else '—'
def dist(title, f, keys=None, top=None):
    ca, cb = collections.Counter(f(e) for e in A), collections.Counter(f(e) for e in B); ks = keys or [k for k, _ in (ca + cb).most_common(top)]
    o = [f'## {title}', '', f'| | {SYM} 件数の割合 | {SYM} 2R | EURUSD 件数の割合 | EURUSD 2R |', '|---|---|---|---|---|']
    for k in ks: o.append(f"| {k} | {round(100 * ca[k] / len(A))}% | {r2([e for e in A if f(e) == k])} | {round(100 * cb[k] / len(B))}% | {r2([e for e in B if f(e) == k])} |")
    return o + ['']
yrs = collections.Counter(e['yr'] for e in A)
out += ['## ⑥ 年ごとの件数', '', ' '.join(f'{y}:{n}' for y, n in sorted(yrs.items())), '', f"残す年（{'・'.join(map(str, HOLD))}）の入り：{sum(yrs[y] for y in HOLD)} 件", '']
ld = [abs(e['px'] - e['lv']) / e['a4'] for e in A if e.get('lv') is not None and e.get('a4')]; ldb = [abs(e['px'] - e['lv']) / e['a4'] for e in B if e.get('lv') is not None and e.get('a4')]
out += ['## ④ 根拠の線と入った値の離れ（H4 ATR、中央・9 割）', '', f'{SYM} {np.median(ld):.2f}・{np.percentile(ld, 90):.2f}　EURUSD {np.median(ldb):.2f}・{np.percentile(ldb, 90):.2f}', '',
        '## 損切りの幅 R（H4 ATR、中央・9 割）', '', f"{SYM} {np.median([e['Ra4'] for e in A]):.2f}・{np.percentile([e['Ra4'] for e in A], 90):.2f}　EURUSD {np.median([e['Ra4'] for e in B]):.2f}・{np.percentile([e['Ra4'] for e in B], 90):.2f}", '']
out += dist('⑤ 時間帯（日本時間、4 時間ごと）', lambda e: f"{fy(e['te']).hour // 4 * 4:02d}時台", [f'{h:02d}時台' for h in range(0, 24, 4)])
out += dist('⑤ 曜日（日本時間）', lambda e: '月火水木金土日'[fy(e['te']).weekday()], list('月火水木金土'))
out += dist('⑦ 線の種類', lambda e: e['hk'].split('・')[0], top=9)
out += dist('⑦ きっかけ', lambda e: e['trig'], top=6)
n4 = lambda e: (lambda n: '数えなし' if not n else f'{n}波' if n < 5 else '5波以上')(((e['lab'].get('H4') or {}).get('own') or {}).get('n'))
nd = lambda e: (lambda n: '数えなし' if not n else f'{n}波' if n < 5 else '5波以上')(((e['lab'].get('D1') or {}).get('own') or {}).get('n'))
W6 = ['1波', '2波', '3波', '4波', '5波以上', '数えなし']
out += dist('⑦ 日足の波', nd, W6) + dist('⑦ H4 の波', n4, W6)
out += dist('⑦ H4・1時間のダウ（自分の向き＝1）', lambda e: f"H4 {e['h4']}・H1 {e['h1']}", ['H4 1・H1 1', 'H4 1・H1 -1', 'H4 -1・H1 1', 'H4 -1・H1 -1'])
open(f'{R}/symchk.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
