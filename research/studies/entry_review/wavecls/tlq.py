# 12/26 (user: 「1時間のトレンドラインが全然効いてないとこを効いてる判定している。4時間でも起きてそう」).
# For every wide_nt entry with a 推進TL ground: on the line's own TF, from its first point to the touch, count
#   xc = closes beyond the line (episodes), xd = bars wholly beyond it (12/26: 「ローソク足が線から完全に離れる」), dmax = the deepest close beyond (ATR4), xw = bars whose wick went beyond but closed back (pierces), and the rule's own count nbreaks (closes past 0.05 ATR4 after the 2nd point).
# Output results/tl_quality.json and a short table. Run from the scratchpad.
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
ER = '/home/user/trade-app/research/studies/entry_review'; WB = os.environ.get('WB', 'wide_lv')   # 12/27: the base population folder
L = json.load(open(f'{ER}/results/{WB}/labels.json')); C = {(c['te'], c['v']): c for c in json.load(open(f'{ER}/results/{WB}/wide.json'))}
BAR = {'H1': (H1J, None), 'H4': (HJ, None)}
import numpy as np
H1h = None
def tfbars(tf):
    if tf == 'H4': return HJ, Hh, Hl, Hc
    if tf == 'D1': return DJ, Dh, Dl, Dc
    J, o, h, l, c = None, None, None, None, None
    return _H1
_m = bars('1h', 60); _H1 = (_m[0], _m[1], _m[2], _m[3])
out = []
for e in L:
    c = C[(e['te'], e['v'])]; v, t0, te, a4 = c['v'], c['t0'], c['te'], c['a4']
    if '推進TL' not in e['line']: continue
    i0 = MJ.searchsorted(t0, 'right') - 1; x = (Ml if v > 0 else Mh)[i0 - 3:i0 + 1]; x = float(x.min() if v > 0 else x.max())
    for g in grounds(v, t0, x, a4):
        if g[0] != 'tl': continue
        r = g[3]; tf = g[1].split()[-1]; J, Hh_, Hl_, Hc_ = tfbars(tf)
        # 12/26 fix: the line's points are bar START times (as the chart); J are bar END times. cand_v7's lv_at matches r[2] against J and so
        # sits one bar early (a close above the line on the chart could count as a break). Here the line is valued as the chart draws it.
        BLm = {'H1': 60, 'H4': 240, 'D1': 1440}[tf]; ia, ib = J.searchsorted(r[2] + BLm), J.searchsorted(r[4] + BLm)
        lvp = lambda k: r[3] + (r[5] - r[3]) * (k - ia) / max(1, ib - ia)
        k0, k1 = ia + 1, J.searchsorted(t0, 'right') - 1
        xc = xw = xd = 0; out_ = False; dmax = 0.0; brk = []
        for k in range(k0, k1):
            lv = lvp(k); bc = v * (Hc_[k] - lv) < 0; bw = v * ((Hl_ if v > 0 else Hh_)[k] - lv) < 0
            far = (Hh_ if v > 0 else Hl_)[k]; bd = v * (far - lv) < 0          # the whole candle beyond the line
            if bc and not out_: xc += 1; brk.append(int(J[k]))
            if bw and not bc: xw += 1
            if bd: xd += 1
            if bc: dmax = max(dmax, float(v * (lv - Hc_[k]) / a4))
            out_ = bc
        out.append(dict(te=te, v=v, tf=tf, mfe=e['mfe'], h1=(e['lab']['H1']['own'] or {}).get('n'), xc=xc, xw=xw, xd=xd, dmax=round(dmax, 2), brk=brk, t0=int(t0), nb=nbreaks(r, t0, tf, v),
                        bars=int(k1 - k0), ta=int(r[2]), pa=float(r[3]), tb=int(r[4]), pb=float(r[5])))
json.dump(out, open(f'{ER}/results/tl_quality.json', 'w'))
r2 = lambda X: f"{len(X)} 件・2R {sum(x['mfe'] >= 2 for x in X) / len(X):.0%}" if X else '0 件'
for tf in ('H1', 'H4', 'D1'):
    X = [x for x in out if x['tf'] == tf]
    if not X: continue
    print(f'## {tf}（{len(X)}）')
    for nm, f in (('終値で 0 回越え', lambda x: x['xc'] == 0), ('終値で 1 回', lambda x: x['xc'] == 1), ('終値で 2 回以上', lambda x: x['xc'] >= 2)):
        print(' ', nm, r2([x for x in X if f(x)]))
    for nm, f in (('ヒゲの突き抜け 0〜2', lambda x: x['xw'] <= 2), ('3〜5', lambda x: 3 <= x['xw'] <= 5), ('6 以上', lambda x: x['xw'] >= 6)):
        print(' ', nm, r2([x for x in X if f(x)]))
