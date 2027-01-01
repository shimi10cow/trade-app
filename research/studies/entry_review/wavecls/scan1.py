# 1/1 scan1: あなた「やり直す。H4 の 4・6 波で 1 個作る。その後、上の時間足・H1・根拠の線（カット 1・カット 2・8 時間の決まり・線の種類）で、効くかどうか全部見てみる。通貨は 11」
#  → results/eu21c/scan1.md（読むだけ）。本線＝H4 の自分の向きの 4・6 波（新しい数え：週足は前のまま、日足・H4・H1 は新しい決まり）、11 ペア、重なりなし。物差し＝A2 の R（a2_all.json）。
#  根拠の線＝触れた時の線 ＋ 触れてから入るまでに届いた線（review48 と同じ）。カット 1＝H1 の TL だけ × 20・75 の開き 3 ATR 以上。カット 2＝根拠の水平線を、触れた後（後で届いた線は届いた時）〜入るまでに H1 の終値で越えた。
#  8 時間の決まり＝2 点の間が 8 時間未満の H1 の TL を根拠から外すと、根拠が残らない入り。たまたま確かめ：ペアの中で R を混ぜて 300 回、その組と残りの差が同じくらい出る割合。
import random
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review48.py').read().split("# H1 close break per horizontal")
head, tail = src[0], src[1].split("def h1only")[0]
head = head.replace("L2 = [e for e in AL if n4(e) in (4, 6)]", """NEWL = {}
for nm, d in DIRS.items():
    X_ = json.load(open(f'{ER}/results/{d}/htf_D1_H4_all.json')); A_ = json.load(open(f'{ER}/results/{d}/a2_all.json'))
    for k, x in X_.items(): NEWL[(nm, k)] = (x['new'], A_[k][0])
for e in AL: e['_new'], e['_r'] = NEWL[(e['_s'], f"{e['te']},{e['v']}")]
nn = lambda e, tf: (e['_new'][tf] or {}).get('n') or 0
L2 = [e for e in AL if nn(e, 'H4') in (4, 6)]""")
exec(head); exec("# H1 close break" + tail)
h1only = lambda hk: (lambda ks, tl: len(tl) == len(ks) and {k.split()[-1] for k in tl} == {'H1'})(hk.split('・'), [k for k in hk.split('・') if k.startswith('推進TL')])
cut1 = lambda e, t: h1only(e['_hk' + t]) and (e['hs'].get('gap') or 0) >= 3
B = L2; PR = sorted({e['_s'] for e in B}); print(len(B), PR)
hsp = lambda x: (x['t2'] - x['t1']) / 60
short8 = lambda e: [x for x in e['_gx1'] if 'p1' in x and x['k'].endswith('H1') and hsp(x) < 8]
def ltype(e):
    tl = {g['k'].split()[-1] for g in e['_gx1'] if 'p1' in g}; hz = any('p1' not in g and 'p' in g for g in e['_gx1'])
    if hz and tl: return '水平線と TL の両方'
    if hz: return '水平線だけ'
    return 'TL だけ（H1 だけ）' if tl == {'H1'} else 'TL だけ（H4・日足の TL あり）' if tl else '線なし'
wb = lambda n, top: '数えなし' if not n else f'{n} 波' if n < top else f'{top} 波以上'
def ma(e):
    if not e['ma'].get('x'): return 'クロス前'
    return 'クロス済み・75 が向き' if e['ma'].get('ok') else 'クロス済み・75 が逆か平ら'
pbk = lambda e: 'クロス前' if not e['ma'].get('x') else f"押し {min(e['pbn'], 5)} 回目{'以上' if e['pbn'] >= 5 else ''}" if e['pbn'] >= 1 else '押し 0 回目'
F = {'上の時間足｜週足の波': lambda e: wb(nn(e, 'W1'), 7), '上の時間足｜日足の波': lambda e: wb(nn(e, 'D1'), 7),
     '上の時間足｜H4 の波 × 日足の波': lambda e: f"H4 {nn(e, 'H4')} 波 × 日足 {'数えなし' if not nn(e, 'D1') else '1〜2 波' if nn(e, 'D1') <= 2 else '3 波' if nn(e, 'D1') == 3 else '4〜6 波' if nn(e, 'D1') <= 6 else '7 波以上'}",
     'H1｜H1 の波': lambda e: wb(nn(e, 'H1'), 7), 'H1｜20・75 の MA': ma, 'H1｜クロス後の押しの回数': pbk,
     '根拠｜カット 1（H1 の TL だけ × 開き 3 以上）': lambda e: '当たる' if cut1(e, '1') else '当たらない',
     '根拠｜カット 2（水平線を H1 の終値で越えた）': lambda e: '当たる' if e['_n1'] > 0 else '当たらない',
     '根拠｜8 時間の決まり（根拠が 8 時間未満の H1 TL だけ）': lambda e: '当たる' if short8(e) and len(short8(e)) == len(e['_gx1']) else '当たらない',
     '根拠｜線の種類': ltype}
for e in B: e['_f'] = {k: f(e) for k, f in F.items()}
def dd(g):
    eq = np.r_[0, np.cumsum([e['_r'] for e in sorted(g, key=lambda e: e['te'])])]; return (np.maximum.accumulate(eq) - eq).max()
def diff(g_ids, key):
    g = [e[key] for e in B if id(e) in g_ids]; r = [e[key] for e in B if id(e) not in g_ids]; return np.mean(g) - np.mean(r)
random.seed(1); NULL = []
byp = {p: [e for e in B if e['_s'] == p] for p in PR}
for t in range(300):
    for p, es in byp.items():
        rs = [e['_r'] for e in es]; random.shuffle(rs)
        for e, r in zip(es, rs): e.setdefault('_rn', []).append(r)
RN = np.array([e['_rn'] for e in B]); RR = np.array([e['_r'] for e in B]); m0 = RR.mean()
o = ['# 本線（H4 の 4・6 波、新しい数え）の中で、条件 1 つずつ（11 ペア、A2）', '', f"本線：{len(B)} 件・合計 {RR.sum():+.0f}R・1 件あたり {m0:+.3f}R・DD {dd(B):.0f}R（前半 {np.mean([e['_r'] for e in B if e['yr'] <= 2014]):+.3f}・後半 {np.mean([e['_r'] for e in B if e['yr'] > 2014]):+.3f}）。", '',
     '各行：その組だけの成績。「残りとの差」＝その組の 1 件あたり − それ以外の 1 件あたり。「たまたま」＝ペアの中で R を混ぜて 300 回、同じ大きさ以上の差が出た割合（5% 未満なら、たまたまでは出にくい差）。「低いペア」＝5 件以上あるペアのうち、そのペアの残りより低いペアの数。', '']
sec = None
for k in F:
    s, nmk = k.split('｜')
    if s != sec: o += ['', f'## {s}', '']; sec = s
    o += [f'### {nmk}', '', '| 組 | 件数 | 1 件あたり | 合計 R | DD | 前半・後半 | 残りとの差 | たまたま | 低いペア |', '|---|---|---|---|---|---|---|---|---|']
    vals = sorted({e['_f'][k] for e in B}, key=lambda v: (len(v), v))
    for v in vals:
        msk = np.array([e['_f'][k] == v for e in B])
        if msk.sum() < 20 or (~msk).sum() < 20: continue
        g = [e for e, m in zip(B, msk) if m]; d = RR[msk].mean() - RR[~msk].mean()
        nd = RN[msk].mean(0) - RN[~msk].mean(0); pv = np.mean(np.abs(nd) >= abs(d))
        a = [e['_r'] for e in g if e['yr'] <= 2014]; b = [e['_r'] for e in g if e['yr'] > 2014]
        lo = cnt = 0
        for p in PR:
            x = [e['_r'] for e in g if e['_s'] == p]; y = [e['_r'] for e in byp[p] if e['_f'][k] != v]
            if len(x) >= 5 and y: cnt += 1; lo += np.mean(x) < np.mean(y)
        o.append(f"| {v} | {len(g)} | {RR[msk].mean():+.3f} | {RR[msk].sum():+.0f} | {dd(g):.0f} | {np.mean(a) if a else 0:+.2f}・{np.mean(b) if b else 0:+.2f} | {d:+.3f} | {100*pv:.0f}% | {lo}/{cnt} |")
open(f'{ER}/results/eu21c/scan1.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
