"""1/2 V3・V4（あなた）:
V3「直前の下落が強すぎる時（GBPUSD 2023-04-17）は、M15 で転換して 2 回目だけ入る、または H1 が転換してから」：
 触れるまでの動きの強さ＝触れる前 8 時間・24 時間の一番高い所から転換の底まで（買い、ATR4）。× H1 のダウ（e.h1）。
V4「根拠が TL で、TL の向きにジグザグに上がり（下がり）続けている中の、ただの高値（安値）更新はいらない。
 どこかで切り下げて（切り上げて）きて、それを転換させて入るのは OK。ダブルボトム（トップ）の定義から外れていれば、ただの更新」：
 ダウ転換の入りで、ネックの前の高値がネック以下（＝高値を切り上げてきた、②）、かつ 底が 1 つ前の M15 の谷より 0.3 ATR4 以上高い（＝安値も切り上げ、ダブルボトムではない）→ V4。
 チャートは根拠が TL の V4 を 15 件。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, json, os, shutil, collections
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4dow.py')
L, D, c, cat, ZZ, MV, PREV = G['L'], G['D'], G['c'], G['cat'], G['ZZ'], G['MV'], G['PREV']
Q = G['G']; dn, n = Q['dn'], Q['n']; ks, HZK, h4n = G['ks'], G['HZK'], G['h4n']
out = ['# V3・V4（今の条件の後、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。', '', '## V3：触れるまでの動きの強さ（ダウ転換の入り）', '']
for hrs in (8, 24):
    X = [e for e in D if (id(e), hrs) in MV]
    out += [f'### 触れる前 {hrs} 時間の一番高い所から底まで（ATR4）', '', '| 強さ | 全部 | H1 のダウが入りの向き | H1 のダウが逆 |', '|---|---|---|---|']
    for a, b in ((0, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 99)):
        Y = [e for e in X if a <= MV[(id(e), hrs)] < b]
        out.append(f"| {a}〜{b if b < 99 else ''} | {c(Y)} | {c([e for e in Y if e.get('h1') == 1])} | {c([e for e in Y if e.get('h1') == -1])} |")
    out += ['', '| 切る | 切った分 | 残り（全部） |', '|---|---|---|']
    for x in (1.5, 2, 3):
        C_ = set(id(e) for e in X if MV[(id(e), hrs)] >= x); C2 = set(id(e) for e in X if MV[(id(e), hrs)] >= x and e.get('h1') == -1)
        out.append(f"| {x} 以上 | {c([e for e in X if id(e) in C_])} | {c([e for e in L if id(e) not in C_])} |")
        out.append(f"| {x} 以上 かつ H1 のダウが逆 | {c([e for e in X if id(e) in C2])} | {c([e for e in L if id(e) not in C2])} |")
    out.append('')
def v4(e):
    if cat(e) != '②' or id(e) not in ZZ: return False
    tn, z = ZZ[id(e)]; lows = [p for p in z if p[0] == -1 and p[1] < tn - 1]; pb = e['v'] * e['nk']['pb']   # 谷はネックより前のもの
    if not lows: return False
    return pb - lows[-1][2] >= 0.3 * e['a4']
V = [e for e in D if v4(e)]; TLb = lambda e: not (ks(e) & HZK)
out += ['## V4：ただの高値（安値）更新（高値も安値も切り上げてきて、その高値を抜いた、ダブルボトムではない）', '', '| | TL だけが根拠 | 水平線あり | 全部 |', '|---|---|---|---|',
        f"| V4 | {c([e for e in V if TLb(e)])} | {c([e for e in V if not TLb(e)])} | {c(V)} |",
        f"| ダウ転換の残り | {c([e for e in D if not v4(e) and TLb(e)])} | {c([e for e in D if not v4(e) and not TLb(e)])} | {c([e for e in D if not v4(e)])} |",
        f"| V4（TL だけ）を切った残り（全部） | | | {c([e for e in L if not (v4(e) and TLb(e))])} |", '']
# あなたのコメント 22 件で合うか
ANS = json.load(open('db/dow23_ans_20270102.json')); SEL = json.load(open('results/sel_dm_20270102_before_v4.json' if os.path.exists('results/sel_dm_20270102_before_v4.json') else 'results/sel_dm_20270102.json'))
m = lambda t: str(pd.Timestamp(int(t) * 60, unit='s'))[:16]
byk = {(e['_s'], f"{e['te']},{e['v']}"): e for e in D}
out += ['### あなたのコメントとの照らし合わせ（②③ の 30 件）', '', '| 通貨 | 入り | 組 | V4 | あなた |', '|---|---|---|---|---|']
for s_, S in SEL.items():
    for k, it in S.items():
        e = byk.get((s_, k))
        if not e: continue
        note = next((d['note'] for i, d in ANS.items() if i.startswith(s_) and d.get('t') and abs(d['t'] - e['te']) <= 720), '')
        out.append(f"| {s_} | {m(e['te'])} | {cat(e)} | {'V4' if v4(e) else ''} | {note.replace(chr(10), ' ')} |")
open('results/rep4v34_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
# V4 のチャート 15 件（TL だけが根拠、7 通貨、届いた 6 件）
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
X = sorted([e for e in V if TLb(e) and e['_s'] in PG], key=lambda e: (e['_s'], e['te']))
by = collections.defaultdict(list)
for e in X: by[e['_s']].append(e)
pick = []; i = 0
while len(pick) < 15 and any(by.values()):
    s_ = PG[i % len(PG)]; i += 1
    if by[s_]: pick.append(by[s_].pop(len(by[s_]) // 2))
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_v4.json'): shutil.copy(p, 'results/sel_dm_20270102_before_v4.json')
o2 = {s_: {} for s_ in PG}
for e in pick:
    tn, z = ZZ[id(e)]; lo = [q for q in z if q[0] == -1 and q[1] < tn - 1][-1]
    import numpy as np
    xl = [dict(k='hz', lab='1 つ前の M15 の谷' if e['v'] > 0 else '1 つ前の M15 の山', tf='M15', ta=0, pa=float(e['v'] * lo[2]), tb=e['te'], pb=float(e['v'] * lo[2]), t0=0, br=0)]
    o2[e['_s']][f"{e['te']},{e['v']}"] = dict(score=0, item='V4', xl=xl, look=f"V4 の候補：ダウ転換だが、ネックの前の高値がネック以下で、底も 1 つ前の M15 の谷より高い（ダブルボトムではない）。ただの高値更新に見えるか。根拠は TL だけ（{'・'.join(sorted(ks(e)))}）。",
        parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']], kinds='・'.join(sorted(ks(e))), res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
    print('V4', e['_s'], m(e['te']), e['okc'])
json.dump(o2, open(p, 'w'), ensure_ascii=False, indent=1)
