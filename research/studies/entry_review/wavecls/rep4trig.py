"""1/2 あなた「M15 がただの高値更新・安値更新で入っている所の、そもそもの成績を見たい。エリアや条件でも違うかも。ダブルボトムの定義はあるが、ダウ転換・高値更新で入っているのは何なのか」:
今の条件（4,693 件）で、M15 の入りのきっかけ（trig）ごと。定義（cand_v7 の trig8、買いで書く、売りは逆）：
 ダウ転換＝線に触れた後の一番安い安値（線の 1 ATR4 下〜少し上）を底にして、その底を作る前の最後の M15 の戻り高値（ネック）を M15 の終値で越えたら入る（＝ただの高値更新。V 字の底も入る）。
 ダブルボトム＝底と、その前の安値が 0.3 ATR4 以内でどちらも線のところ、その間の高値（ネック）を M15 の終値で越えたら入る。先に越えた方で入る。
 頭の「TL抜け→」＝触れる 4 時間前〜入りまでに M15 の調整 TL が割れていた。「TL未抜け→」＝M15 の調整 TL はあるが、入りの時まだ割れていない。頭なし＝M15 の調整 TL がない。
スプ込み 2R。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4re7.py')
L, h4n, c, COL, WS, ks, HZK, dn = G['L'], G['h4n'], G['c'], G['G']['COL'], G['WS'], G['ks'], G['HZK'], G['dn']
kind = lambda e: e['trig'].replace('M15 ', '').replace('ボトム', '').replace('トップ', '')
TR = ['ダウ転換', 'TL抜け→ダウ転換', 'TL未抜け→ダウ転換', 'ダブル', 'TL抜け→ダブル', 'TL未抜け→ダブル']
H3 = {'砦', '前の高値', '出入口'}
BS = [('TL だけ', lambda e: not (ks(e) & HZK)), ('砦・前の高値・出入口', lambda e: bool(ks(e) & H3)), ('2回止まった・ネック（砦などなし）', lambda e: bool(ks(e) & HZK) and not (ks(e) & H3))]
out = ['# M15 の入りのきっかけごと（今の条件の後、11 通貨、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。', '',
       '## 1. きっかけ × H4 の波', '', '| きっかけ | H4 押し 2 波 | 4 波 | 6 波 | 8 波 | まとめ | 割合 |', '|---|---|---|---|---|---|---|']
for k in TR:
    X = [e for e in L if kind(e) == k]
    out.append(f'| {k} | ' + ' | '.join(c([e for e in X if h4n(e) == w]) for w in WS) + f' | {c(X)} | {100 * len(X) / len(L):.0f}% |')
out.append(f"| ダウ転換（3 つ合わせ） | " + ' | '.join(c([e for e in L if h4n(e) == w and 'ダウ転換' in e['trig']]) for w in WS) + f" | {c([e for e in L if 'ダウ転換' in e['trig']])} | {100 * sum('ダウ転換' in e['trig'] for e in L) / len(L):.0f}% |")
out.append(f"| ダブル（3 つ合わせ） | " + ' | '.join(c([e for e in L if h4n(e) == w and 'ダブル' in e['trig']]) for w in WS) + f" | {c([e for e in L if 'ダブル' in e['trig']])} | {100 * sum('ダブル' in e['trig'] for e in L) / len(L):.0f}% |")
out += ['', '## 2. きっかけ × 根拠（まとめ）', '', '| きっかけ | ' + ' | '.join(t for t, _ in BS) + ' |', '|---' * (len(BS) + 1) + '|']
for k in TR: out.append(f'| {k} | ' + ' | '.join(c([e for e in L if kind(e) == k and f(e)]) for _, f in BS) + ' |')
out += ['', '## 3. きっかけ × 日足の塊（まとめ）', '', '| きっかけ | ' + ' | '.join(t for t, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
for k in TR: out.append(f'| {k} | ' + ' | '.join(c([e for e in L if kind(e) == k and f(e)]) for _, f in COL) + ' |')
open('results/rep4trig_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
