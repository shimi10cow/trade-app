"""1/2 あなた「消した方がいい通貨ペアはあるか。エントリーを同時に持っているところも、消した方がいいものを見たい」: 今の土台（H4 押し 4 波、消し 3 つ後）を
通貨ごと・dup（同じ入り足・同じ向きで何件目）・nopen（前の同じ向きの入りがまだ持っている数：損切りも 2R もまだ）で分ける。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4ma.py')
K0, r, yr, st, S = G['K'], G['r'], G['yr'], G['st'], G['G']['G']['G']['S']
K = [e for e in K0 if not ((st(e) or {}).get('gap') is not None and st(e)['gap'] >= 3)]
f = lambda L: f"{round(r(L))}%" if len(L) >= 30 else (f"（{round(r(L))}%）" if L else '—')
hf = lambda L: f"{f([e for e in L if yr(e['te']) <= 2014])} / {f([e for e in L if yr(e['te']) > 2014])}"
U = [e for e in K if e['dup'] == 1]
out = ['# 今の土台：通貨・同時に持つ入り（11 通貨、1/2）', '', f'土台 {len(K)} 件・{f(K)}。うち同じ入り足・同じ向きの 1 件目（dup＝1）は {len(U)} 件・{f(U)}。スプ込み 2R、前半〜2014 / 後半 2015〜。', '',
       '## 通貨ごと', '', '| 通貨 | 入り（全部） | 2R | 前半 / 後半 | 1 件目だけ（dup＝1） | 2R | 前半 / 後半 |', '|---|---|---|---|---|---|---|']
for s in S:
    L = [e for e in K if e['_s'] == s]; M = [e for e in L if e['dup'] == 1]
    out.append(f"| {s} | {len(L)} | {f(L)} | {hf(L)} | {len(M)} | {f(M)} | {hf(M)} |")
out += ['', '## 同じ入り足・同じ向きで何件目か（dup）', '', '| dup | 入り | 2R | 前半 / 後半 |', '|---|---|---|---|']
for k in (1, 2, 3):
    L = [e for e in K if (e['dup'] == k if k < 3 else e['dup'] >= 3)]
    out.append(f"| {k if k < 3 else '3 以上'} | {len(L)} | {f(L)} | {hf(L)} |")
out += ['', '## 前の同じ向きの入りをまだ持っている数（nopen、1 件目だけ）', '', '| nopen | 入り | 2R | 前半 / 後半 |', '|---|---|---|---|']
for k in (0, 1, 2, 3):
    L = [e for e in U if (e['nopen'] == k if k < 3 else e['nopen'] >= 3)]
    out.append(f"| {k if k < 3 else '3 以上'} | {len(L)} | {f(L)} | {hf(L)} |")
out += ['', '## 逆向きの入りをまだ持っている（opp、1 件目だけ）', '', '| opp | 入り | 2R | 前半 / 後半 |', '|---|---|---|---|']
for k in (False, True):
    L = [e for e in U if bool(e.get('opp')) == k]
    out.append(f"| {'あり' if k else 'なし'} | {len(L)} | {f(L)} | {hf(L)} |")
open('results/rep4pair_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
