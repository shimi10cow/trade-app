"""1/2 あなた V1・V2「根拠の線（TL・水平線）を抜けすぎている入り、入りの時点でその線に戻れていない入りを切りたい。H1 のダウが逆なら切る、も合わせて」:
今の条件（4,693 件）で、触れた線（e.lv の線）について（買いで書く、売りは逆）：
 抜け＝M15 の転換の底（nk.pb）が、底の時の線の値よりどれだけ下か（H4 の ATR の何倍、＋が抜けた）。
 戻り＝入りの値（px）が、入りの時の線の値より上か（戻れた）下か（戻れていない）。
 線の値：TL は gx の 2 点を延ばす（触れた時の値が lv に一番近い TL）、水平線は lv のまま。
 H1 のダウ：e.h1（1＝入りの向き、−1＝逆）。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections
import numpy as np, pandas as pd
SP = '/tmp/claude-0/s/784052288241/scratchpad/'
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4re7.py')
L, c = G['L'], G['c']
def lf(e):
    # 1/2: gx の TL の 2 点は触れた線と値がずれる（別に引いた線）ので、傾きだけを借りて、触れた時（t0）の値 lv から延ばす
    hk = e.get('hk') or e.get('line') or ''
    tl = [g for g in e.get('gx') or [] if 't2' in g and 'p2' in g and g['t2'] != g['t1'] and 'TL' in g['k']]
    if 'TL' in hk and tl:
        g = next((g for g in tl if g['k'] in hk), tl[0]); sl = (g['p2'] - g['p1']) / (g['t2'] - g['t1'])
        return 'TL', (lambda t: e['lv'] + sl * (t - e['t0']))
    if 'TL' in hk: return 'TL（傾き不明）', (lambda t: e['lv'])
    return '水平線', (lambda t: e['lv'])
R = []; NOT = 0
# 1/2: あなたの例（CADJPY 2015-05-18・EURJPY 2026-08-20・EURJPY 2020-11-30）は、転換の底だけでは抜けが小さい（0.03〜0.86）。
# 触れる 24 時間前から入りまでの M15 で測り直す：一番深いヒゲ（_w）、線の向こうの終値の一番深い所（_cd）、線の向こうで閉じた本数（_n）。
for s_ in sorted({e['_s'] for e in L}):
    M = pd.read_pickle(f'{SP}{s_}_long_server.pkl').resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    H, Lo, C = M.h.values, M.l.values, M.c.values
    for e in [e for e in L if e['_s'] == s_]:
        nk = e.get('nk') or {}
        if nk.get('pn') is None: NOT += 1; continue
        v = e['v']; col = H if v > 0 else Lo; idx = None
        for o in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - o; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; break
        if idx is None: NOT += 1; continue
        k, f = lf(e); a_ = e['a4']
        i0 = idx.searchsorted(pd.Timestamp((e['t0'] - 24 * 60) * 60, unit='s')); i1 = idx.searchsorted(pd.Timestamp(e['te'] * 60, unit='s'))
        ts = idx[i0:i1].asi8 // 60_000_000_000; ln = e['lv'] + (np.array([f(t) for t in ts]) - e['lv'])
        w = v * (ln - (Lo if v > 0 else H)[i0:i1]) / a_; cd = v * (ln - C[i0:i1]) / a_
        if not len(ts): NOT += 1; continue
        e['_k'] = k; e['_w'] = float(w.max()); e['_cd'] = float(cd.max()); e['_n'] = int((cd > 0).sum()); e['_r'] = v * (e['px'] - f(e['te'])) / a_; R.append(e)
print('時間が合わない・底なし', NOT)
print(len(L), len(R))
out = ['# V1・V2：根拠の線を抜けすぎた入り × H1 のダウ（今の条件の後、1/2）', '', f'対象 {len(R)} 件（全 {len(L)} 件、時間が合わない {NOT} 件）{c(R)}。セル＝スプ込み 2R（件数）前半/後半。',
       '測り方（買いで書く）：触れる 24 時間前から入りまでの M15 で、線より下のヒゲの一番深い所、線より下の終値の一番深い所（H4 の ATR の何倍）、線より下で閉じた本数。TL は触れた時の値から傾きで延ばした。入りで戻れていない＝入りの値が線より下。', '']
ME = [('一番深いヒゲ', '_w', [0, .3, .6, 1, 1.5, 2]), ('一番深い終値', '_cd', [0, .3, .6, 1, 1.5]), ('線の向こうで閉じた本数', '_n', [1, 3, 6, 10, 20])]
for K in ('TL', '水平線'):
    X = [e for e in R if e['_k'].startswith(K)]
    out += [f'## {K}（{len(X)} 件 {c(X)}）', '']
    for nm, fld, TH in ME:
        out += [f'### {nm}：「何以上全部カット」', '', '| 切る | 切った分 | うち H1 のダウが逆 | 残り（全部から切った） | 残り（H1 のダウが逆だけ切った） |', '|---|---|---|---|---|']
        out.append(f'| 全く抜けていない（{nm}≦0） | {c([e for e in X if e[fld] <= 0])} | | | |')
        for x in TH:
            C_ = [e for e in X if e[fld] >= x]; C2 = [e for e in C_ if e.get('h1') == -1]; s1 = set(map(id, C_)); s2 = set(map(id, C2))
            out.append(f'| {x} 以上 | {c(C_)} | {c(C2)} | {c([e for e in L if id(e) not in s1])} | {c([e for e in L if id(e) not in s2])} |')
        out.append('')
    C3 = [e for e in X if e['_r'] < 0]
    out += [f'入りで戻れていない：{c(C3)}', '']
open('results/rep4v12_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
