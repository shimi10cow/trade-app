# 12/30 mkaud: AUDUSD-CX* items — あなた「強いところと弱いところみたいな、ちゃんとカウントできているか見たい audusd」。aud21 keep2a、2 通貨で傾向が合ったマス
#  弱い W1〜W3・強い S1〜S3 を 5 件ずつ（2R 届いた・届かず半々、年に散らす）。波の数え（W1〜H1）と押しの数え（案 D）を印で出す。
# 12/30 mkpbx3: 案 D で 1 つの押しに変わった所（h1pbx3.json d=1）20 件、組 R。前の組 P・Q と別。
# (from mkpbx2) 12/30 mkpbx2: 付け直した数え（h1pbx2.json）の確かめ、前の 20 件と別の 20 件（組 Q1 数える 7・Q2 合わせて 1 つ 7・Q3 上げが小さい 6）。
# (from mkpbx) 12/30 mkpbx: EURUSD-H43P1/P2 items — あなた「クロス付近に押しが被っていた時、カウントされていない。20 件ぐらいチャート出していい」。h1pbx.json の ① 10 件・② 10 件（2R 届いた 5・届かず 5）。作りは mktl2 / mkh43 と同じ、H1 の押しの点を足す。
# (from mktl2) 12/29 mktl2: EURUSD-H43M/N items — あなた「（H1 の TL だけの入りで）MA の間と日足 5波以上を、本当に伸びてるやつと伸びてないやつ 10 件ずつぐらい見たい」。開きが広いを外した後（keep2a）。作りは mkh43 と同じ。
# (from mkh43) 12/29 EURUSD-H43* items (user: 「H4 3波がなんで弱いか、どれぐらい遅れてんのかチャートで見たい」「まんべんなく、100 件ぐらいバーっと出して、流し見でいる・いらんを決めたい」):
#  full20, 1 段目の後（keep1）, 入り足ごとに 1 件, H4 が自分の向きの 3波. 5 組 × 20 件 (A 押し 1回目まで, B 2回目・TL あり, C 2回目・水平線だけ, D 3回目, E 4回目以上),
#  each 組: half 2R reached / half not where possible, spread over the years. Run from the scratchpad.
import os, json, re
os.environ['SYM'] = 'AUDUSD'   # 12/30 AUDUSD（あなた「強いところと弱いところ、ちゃんとカウントできているか見たい」）
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 LINESW=1 BOTRESET=1 NOBLOCK=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys, collections
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'
src = open(f'{ER}/wavecls/mkbot.py').read(); exec('def waves' + src.split('def waves')[1].split('lname = ')[0])
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d %H:%M')
A=None

R_ = f'{ER}/results/aud21'
A = json.load(open(f'{R_}/all.json')); K = {tuple(x) for x in json.load(open(f'{R_}/keep2a.json'))}
LN = collections.defaultdict(list)
for e in A:
    for z in e['hk'].split('・'):
        if z not in LN[(e['te'], e['v'])]: LN[(e['te'], e['v'])].append(z)
wvn = lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= 6 else ('7波以上' if s['n'] % 2 else '8波以上')
w = lambda e, tf: wvn(e['lab'].get(tf, {}).get('own'))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
PX = json.load(open(f'{R_}/h1pbx.json')); P2X = json.load(open(f'{R_}/h1pbx3.json')); kx = lambda e: f"{e['t0']},{e['te']},{e['v']}"
LB = {(x['te'], x['v']): x for x in json.load(open(f'{R_}/labels.json'))}
ew4 = lambda e: ((LB.get((e['te'], e['v'])) or {}).get('ew') or {}).get('H4', {}).get('own') or {}
pbn = lambda e: 0 if not e['ma'].get('x') else (P2X[kx(e)]['pba2'] if kx(e) in P2X else (e['ma'].get('pba') or 0))
pbk = lambda e: 'クロス前' if not e['ma'].get('x') else ('1' if pbn(e) <= 1 else '2' if pbn(e) == 2 else '3+')
wvk = lambda e, tf: (lambda n: None if not n else n if n < 5 else 5)(own(e, tf))
def lt(e):
    ks = e['hk'].split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    return 'TL' if len(tl) == len(ks) else ('hz' if not tl else 'both')
E = [e for e in A if e['dup'] == 1 and (e['t0'], e['te'], e['v']) in K]
G = [('W1 弱い：H1 4波 × 押し 2 回目', [e for e in E if wvk(e, 'H1') == 4 and pbk(e) == '2']),
     ('W2 弱い：H4 5波以上 × 押し 2 回目', [e for e in E if wvk(e, 'H4') == 5 and pbk(e) == '2']),
     ('W3 弱い：水平線と TL が重なった', [e for e in E if lt(e) == 'both']),
     ('S1 強い：H4 4波以降、1波を割っていない × 3波の伸び率 1.34 未満', [e for e in E if (wvk(e, 'H4') or 0) >= 4 and ew4(e).get('b1') is False and ew4(e).get('r31') is not None and ew4(e)['r31'] < 1.34]),
     ('S2 強い：H4 の波が数えなし', [e for e in E if not own(e, 'H4')]),
     ('S3 強い：日足 1波で 4H も 1時間も逆向き', [e for e in E if own(e, 'D1') == 1 and e['h4'] == -1 and e['h1'] == -1])]
NPG = {g[:2]: 5 for g, _ in G}
def pick(L, n):
    L = sorted(L, key=lambda e: e['te']); return L if len(L) <= n else [L[round(i * (len(L) - 1) / (n - 1))] for i in range(n)]
import numpy as np
_m = pd.read_pickle('/tmp/claude-0/s/784052288241/scratchpad/AUDUSD_long_server.pkl'); sys.path.insert(0, '/tmp/claude-0/s/784052288241/scratchpad'); from rvlib import server_to_jst_min
_H1 = _m.resample('1h').agg({'c': 'last'}).dropna(); _H1J = np.asarray(server_to_jst_min(pd.DatetimeIndex(_H1.index))) + 60; _M20 = _H1.c.rolling(20).mean().values
_X = _m.resample('15min').agg({'h': 'max', 'l': 'min'}).dropna(); _XJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(_X.index))); _XH, _XL = _X.h.values, _X.l.values
def start(g, t0):   # 12/29 (user: 「根拠の水平線は起点となったところから横に引っ張って。前も言ってる」): the bar that made the level
    if g.get('hi'): return g['hi']
    if g.get('first'): return g['first']
    if g.get('t1') and g.get('t2'):   # ダブルのネック: the high (or low) between the two bottoms at that price
        a, b = _XJ.searchsorted(g['t1'] - 4 * 1440), _XJ.searchsorted(g['t2'], 'right'); d = np.minimum(abs(_XH[a:b] - g['p']), abs(_XL[a:b] - g['p']))
        if b > a: ex = np.nonzero(d < 1.5e-5)[0]; return int(_XJ[a + (int(ex[-1]) if len(ex) else int(d.argmin()))])   # the last bar at the neck price before the 2nd bottom (found in the check: the neck can come before t1)
        return g['t1']
    return g.get('ev') or t0 - 2 * 1440
def wavesW(te, v):   # waves() + W1 (12/29 user: 「時間足ごとに、切り替えたらその時間足のカウントの場所」)
    now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = []
    for vv in (v, -v):
        mv = [m for m in S['W1'] if m['vw'] == vv]; k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])
        for m in mv[k0:]:
            nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
            M.append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf='W1', w=1, hl=hl))
    M += waves(te, v)
    for mk in M:   # 12/29 (found checking the positions): in winter time a wave mark came one H1 bar late; put each mark on the bar whose high/low is its price
        if mk['tf'] not in _TB: continue
        J, H, L = _TB[mk['tf']]
        for sh in (0, -60, 60):
            k = J.searchsorted(mk['t'] + sh)
            if k < len(J) and J[k] == mk['t'] + sh and (abs(H[k] - mk['p']) < 1.5e-5 or abs(L[k] - mk['p']) < 1.5e-5): mk['t'] += sh; break
    return M
_TB = {}
for _tf, _r in (('H1', '1h'), ('H4', '4h'), ('D1', '1D')):   # 12/30 D1 too (half the D1 marks were 60 min early in winter time)
    _Y = _m.resample(_r).agg({'h': 'max', 'l': 'min'}).dropna(); _TB[_tf] = (np.asarray(server_to_jst_min(pd.DatetimeIndex(_Y.index))), _Y.h.values, _Y.l.values)
import numpy as np
def glns(gx, t0, tend):
    L = []
    for g in gx or []:
        tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'
        if 'p1' in g: L.append(dict(n=len(L) + 1, k='old', lab=g['k'], tf=tf, ta=g['t1'], pa=g['p1'], tb=g['t2'], pb=g['p2'], t0=g['t1'], t1=int(tend), br=0))
        else: ts = int(start(g, t0)); L.append(dict(n=len(L) + 1, k='hz', lab=f"{g['k']} {g['p']:.5f}", tf='H4', ta=ts, pa=g['p'], tb=int(tend), pb=g['p'], t0=ts, t1=int(tend), br=0))
    return L

out = []; n = 0
for g, L in G:
    win = [e for e in L if e['mfe'] >= 2]; lose = [e for e in L if e['mfe'] < 2]; N_ = NPG[g[:2]]; nw = min(len(win), N_ // 2); nw = max(nw, N_ - len(lose)); P = pick(win, nw) + pick(lose, min(len(lose), N_ - nw))
    P.sort(key=lambda e: e['te']); print(g, len(L), '→', len(P), '2R', sum(e['mfe'] >= 2 for e in P))
    for e in P:
        n += 1; v, t0 = e['v'], e['t0']; side = '買い' if v > 0 else '売り'; bt = '底' if v > 0 else '山'
        tend = int(e['te'] + 6 * 60); it = item3(n, e); it['t'] = tend; it['lns'] = glns(e.get('gx'), t0, tend)
        nk = e['nk']; nmk = 'ネック' if nk['k'] == 'db' else '出入口'; res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
        it['marks'] = wavesW(e['te'], v)
        it['marks'] += [dict(t=int(t0) - 15, p=round(e['lv'], 5), txt='触れた', tf='M15', hl=-v), dict(t=int(e['te']) - 15, p=round(e['px'], 5), txt='入る', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt=bt, tf='M15', hl=-v)]
        if nk.get('t1'): it['marks'].append(dict(t=nk['t1'] - 15, p=round(nk['p1'], 5), txt=f'1 つ目の{bt}', tf='M15', hl=-v))
        it['marks'].append(dict(t=nk['tn'] - 15, p=round(nk['pn'], 5), txt=('ネックの' if nk['k'] == 'db' else '出入口の') + ('山' if v > 0 else '谷'), tf='M15', hl=v))
        it['lns'] += [dict(n=len(it['lns']) + 1, k='hz', lab=nmk, tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=tend, pb=nk['pn'], t0=nk['tn'] - 15, t1=tend, br=0),
                      dict(n=len(it['lns']) + 2, k='hz', lab='損切り', tf='M15', ta=int(e['te']) - 15, pa=e['sl'], tb=tend, pb=e['sl'], t0=int(e['te']) - 15, t1=tend, br=0)]
        ma = 'クロス前' if not e['ma'].get('x') else ('クロス済み・75 が向きに傾く' if e['ma'].get('ok') else 'クロス済み・75 は逆か平ら')
        q4 = ew4(e); x4 = f"、1波 {q4['w1']} ATR・3波 ÷ 1波 {q4['r31']}・4波が 1波を{'割った' if q4.get('b1') else '割っていない' if q4.get('b1') is False else '—'}" if q4.get('w1') is not None else ''
        dn = lambda x: '自分の向き' if x == 1 else '逆向き'
        rows = [dict(k='組', c=[dict(t=g, s='w')]),
                dict(k='入り', c=[dict(t=f"AUDUSD {dts(e['te'])} {side}（{re.sub('^M15 ', '', e['trig'])}）、{nmk}で入る、損切り {e['Ra4']:.2f} ATR4 → {res}", s='g')]),
                dict(k='波', c=[dict(t=f"W1 {w(e, 'W1')}・D1 {w(e, 'D1')}・H4 {w(e, 'H4')}・H1 {w(e, 'H1')}{x4}", s='g')]),
                dict(k='ダウ', c=[dict(t=f"日足 {dn(e['d1'])}・H4 {dn(e['h4'])}・1時間 {dn(e['h1'])}", s='g')]),
                dict(k='H1 の MA', c=[dict(t=f"20・75 {ma}、クロス後の押し {pbn(e)} 回目（案 D）" if e['ma'].get('x') else '20・75 クロス前', s='g')]),
                dict(k='根拠', c=[dict(t='・'.join(LN[(e['te'], e['v'])]), s='g')]),
                dict(k='見てほしい所', c=[dict(t='波の数え（足を切り替えるとその足の数え）と、H1 の押しの数え（押し 1・押し 2…）が合っているか', s='w')])]
        it["id"] = f"AUDUSD-CX{g[:2]}-{pd.Timestamp(int(t0) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(t0)
        if e['ma'].get('x') and kx(e) in PX and kx(e) in P2X:
            px = PX[kx(e)]; c = px.get('c1') or px.get('c2'); q = P2X[kx(e)]
            L2 = [(int(b['t']), b['p']) for b in (e['ma'].get('pbx') or [])]
            if q['cls'] == '数える' and c: L2 = sorted(L2 + [(int(c['lo'][0]), c['lo'][1])])
            grp_ = [[x] for x in L2]
            if q['cls'] == '合わせて1つ' and c and grp_: grp_[0] = [(int(c['lo'][0]), c['lo'][1])] + grp_[0]
            it['marks'] += [dict(t=int(px['cx']) - 60, p=round(float(_M20[_H1J.searchsorted(int(px['cx']))]), 5), txt='20・75 クロス', tf='H1', hl=v)]
            for n_, g_ in enumerate(grp_):
                for (t_, p_) in g_: it['marks'].append(dict(t=t_, p=p_, txt=f'押し {n_ + 1}', tf='H1', hl=-v))
            cu = e['ma']['cur']; it['marks'].append(dict(t=int(cu['i']) - 60, p=cu['p'], txt=f"押し {q['pba2']}（入り）", tf='H1', hl=-v))
        it['pts'] = rows; it['mtf'] = 1; it['ln']['_'] = 0; it['q'] = it['text'] = it['kind'] = g
        out.append(it)
json.dump({'at': '2026-12-30', 'marks': {}, 'look': out}, open('review/data/check_AUDUSD.json', 'w'), ensure_ascii=False)
json.dump(out, open(f'{ER}/results/chk_aud_20261230.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
