# 12/27 (user: 「L2 の外側に引き直した線を、ビフォーアフター切り替えできるように 20 件ぐらい。成績が分かれてるところを特に。走り倍率は 3 倍より上とか、
#  成績よくなってるからちゃんと見れてるか見たい。古さ 4 より上も出して」). Three sets, hold-out years left out:
#  WL2  案1 = the line now (results/wide_cd, lines 5_confdraw), 案2 = the line moved out before it is drawn (results/wide_cd5, lines 6_confdraw2);
#       entries that differ (only in one, or 2R reached in one only) first.
#  WM1  走り倍率 (how far the trend ran after the 2nd point ÷ the move that made the line) above 3, from lines_l1/touch_feat.json.
#  WA1  古さ (bars from the 2nd point to the touch ÷ bars between the points) above 4.
# Run from the scratchpad with PTF/CTF = the wide_cd lines.
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, numpy as np
ER = '/home/user/trade-app/research/studies/entry_review'; TLD = '/tmp/claude-0/s/784052288241/scratchpad/tlre'
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d %H:%M')
TFN = {'D1': '日足', 'H4': '4H', 'H1': '1時間'}; TJ = {'H1': H1J, 'H4': HJ, 'D1': DJ}
EA_ = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_cd/wide.json'))}
EB_ = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_cd5/wide.json'))}
PL1 = json.load(open(f'{TLD}/cf2d_ptl.json')); PL2 = json.load(open(f'{TLD}/cd5d_ptl.json'))
def val(r, tf, t):
    J = TJ[tf]; a, b, k = J.searchsorted(r[2]), J.searchsorted(r[4]), J.searchsorted(t, 'right') - 1
    return r[3] + (r[5] - r[3]) * (k - a) / max(1, b - a)
def pull_(e):
    i0 = MJ.searchsorted(e['t0'], 'right') - 1; z = (Ml if e['v'] > 0 else Mh)[i0 - 3:i0 + 1]; return float(z.min() if e['v'] > 0 else z.max())
def touch(r, tf, e): return r[6] == e['v'] and r[0] <= e['t0'] < r[1] and abs(pull_(e) - val(r, tf, e['t0'])) <= 0.3 * e['a4']
LB = lambda r, tf, lab: dict(n=1, k='ptl', tf=tf, ta=int(r[2]), pa=float(r[3]), tb=int(r[4]), pb=float(r[5]), t0=int(r[0]), t1=int(r[1]), br=int(r[7] or 0), lab=lab)
def res(e): return ('2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）") if e else '入らない'
def emark(e, txt='ここで入る'): return dict(t=int(e['te']), p=float(e['px']), txt=txt, vw=e['v'])
def lmarks(r, tf, nm):
    M = [dict(t=int(r[0]) - {'H1': 60, 'H4': 240, 'D1': 1440}[tf], p=float(val(r, tf, r[0])), txt=nm + 'を引いた', vw=-r[6], tf=tf)]
    if r[7]: M.append(dict(t=int(r[7]) - {'H1': 60, 'H4': 240, 'D1': 1440}[tf], p=float(val(r, tf, r[7])), txt=nm + 'が実体で割れた', vw=r[6], tf=tf))
    return M
look_ = []
# ---- WL2
pairs = []
for tf in ('H1', 'H4'):
    same = {(r[2], r[4], r[6]) for r in PL2[tf]}; old = {}
    for r in PL1[tf]:
        if (r[2], r[4], r[6]) not in same: old.setdefault((r[2], r[6]), []).append(r)   # a line of 案1 that 案2 no longer has as it is
    for r2 in PL2[tf]:
        if (r2[2], r2[4], r2[6]) in {(r[2], r[4], r[6]) for r in PL1[tf] if r[2] == r2[2]} or yr(r2[2]) in HO: continue
        c1 = [r for r in old.get((r2[2], r2[6]), []) if r[4] < r2[4] <= r[4] + (r[4] - r[2]) and abs(r2[0] - r[0]) <= r[4] - r[2]]   # moved out: same 1st point, a later 2nd point, drawn about then
        if not c1: continue
        r1 = max(c1, key=lambda r: r[4])
        ea = [e for e in EA_.values() if f'推進TL {tf}' in e['line'] and yr(e['te']) not in HO and touch(r1, tf, e)]
        eb = [e for e in EB_.values() if f'推進TL {tf}' in e['line'] and yr(e['te']) not in HO and touch(r2, tf, e)]
        if not ea and not eb: continue
        a_, b_ = (ea[0] if ea else None), (eb[0] if eb else None)
        diff = (a_ is None) != (b_ is None) or (a_ and b_ and (a_['mfe'] >= 2) != (b_['mfe'] >= 2))
        pairs.append((not diff, tf, r1, r2, a_, b_))
pick = sorted([p for p in pairs if not p[0]], key=lambda p: p[4]['te'] if p[4] else p[5]['te'])
pick = pick[::max(1, len(pick) // 16)][:16] + [p for p in pairs if p[0]][::max(1, len([p for p in pairs if p[0]]) // 4)][:4]
print('WL2 候補', len(pairs), '成績が分かれる', sum(not p[0] for p in pairs))
for i, (_, tf, r1, r2, a_, b_) in enumerate(pick, 1):
    e = a_ or b_; x = item3(i, e)
    rows = lambda r, ee, nm: [dict(k='線', c=[dict(t=f"{nm}：2点目 {dts(r[4])}・引いた {dts(r[0])}" + (f"・実体で割れた {dts(r[7])}" if r[7] else ''), s='g')]),
                              dict(k='この線で', c=[dict(t=(f"{dts(ee['te'])} に入る → {res(ee)}" if ee else '入らない'), s='g' if ee else 'w')])]
    x['lns'] = [LB(r1, tf, f'今の線（{TFN[tf]}）')]; x['marks'] = ([emark(a_)] if a_ else []) + lmarks(r1, tf, '今の線')
    x['pts'] = rows(r1, a_, '案1 今の線') + [dict(k='案2', c=[dict(t=f"外側の線なら → {res(b_)}", s='g')])]
    x['n1'] = '今の線'; x['abName'] = '外側に引き直した線'
    x['alt'] = dict(lns=[LB(r2, tf, f'外側に引き直した線（{TFN[tf]}）')], marks=([emark(b_)] if b_ else []) + lmarks(r2, tf, '外側の線'),
                    pts=rows(r2, b_, '案2 外側の線') + [dict(k='案1', c=[dict(t=f"今の線なら → {res(a_)}", s='g')])])
    x['id'] = f"EURUSD-WL2-{tf}-{dts(e['te']).replace(' ', '-').replace(':', '')}"; x['q'] = x['text'] = x['kind'] = f"{TFN[tf]} 外側への引き直し"
    x['ln']['tf'] = tf; x['ln']['span'] = max(3, (e['te'] - r1[2]) / 1440 + {'H4': 4, 'H1': 1}[tf]); look_.append(x)
# ---- WM1 / WA1
TT_ = json.load(open(f'{ER}/lines_l1/touch_feat.json'))
def item_t(w, tag, nm, i):
    e = EA_[(w['te'], w['v'])]; x = item3(i, e); tf = w['tf']; J = TJ[tf]
    r = [s for s in PL1[tf] if s[2] == w['ta'] and s[4] == w['tb'] and s[6] == w['v']]
    rr = r[0] if r else [0, 0, w['ta'], w['pa'], w['tb'], w['pb'], w['v'], 0]
    b, k = J.searchsorted(w['tb']), J.searchsorted(w['t0'], 'right') - 1
    Hh, Ll = {'H1': (None, None)}, None
    x['lns'] = [LB(rr, tf, f'触れた線（{TFN[tf]}）')]
    x['marks'] = [emark(e)]
    if w.get('steep'): x['lns'].append(dict(LB([0, 0] + w['steep'] + [w['v'], 0], tf, f'急な線（{TFN[tf]}）'), k='old'))
    x['pts'] = [dict(k=nm, c=[dict(t=f"走り倍率 {w['rel']} 倍（線を作った動きの何倍、2点目の後に走ったか）・古さ {w['age']} 倍（2点目から触れるまでの本数 ÷ 1点目から2点目の本数）", s='g')]),
                dict(k='結果', c=[dict(t=res(e), s='g')]), dict(k='立場', c=[dict(t=w['pos'], s='g')]), dict(k='入り', c=[dict(t=e['trig'], s='g')])]
    x['id'] = f"EURUSD-{tag}-{tf}-{dts(e['te']).replace(' ', '-').replace(':', '')}"; x['q'] = x['text'] = x['kind'] = f"{TFN[tf]} {nm}"
    x['ln']['tf'] = tf; x['ln']['span'] = max(3, (e['te'] - w['ta']) / 1440 + {'D1': 20, 'H4': 4, 'H1': 1}[tf]); return x
seen = set()
for tag, lab_, fsel, n in (('WM1', '走り倍率 3 倍より上', lambda w: w['rel'] > 3, 14), ('WA1', '古さ 4 倍より上', lambda w: w['age'] > 4, 14)):
    W = sorted([w for w in TT_ if fsel(w) and (w['te'], w['v']) in EA_ and (w['tf'], w['ta']) not in seen], key=lambda w: w['te'])
    ok = [w for w in W if w['mfe'] >= 2]; ng = [w for w in W if w['mfe'] < 2]
    P = ok[::max(1, len(ok) // (n // 2))][:n // 2] + ng[::max(1, len(ng) // (n // 2))][:n // 2]
    print(tag, '対象', len(W), '2R 届いた', len(ok), '出す', len(P))
    for i, w in enumerate(sorted(P, key=lambda w: w['te']), 1): seen.add((w['tf'], w['ta'])); look_.append(item_t(w, tag, lab_, i))
json.dump(look_, open(f'{ER}/results/chk_l2_20261227.json', 'w'), ensure_ascii=False); print('計', len(look_))
