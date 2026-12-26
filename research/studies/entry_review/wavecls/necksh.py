# 12/26 (user, 24-11: 「足 1 本の山をネックに取るのはおかしい」): the shape of the M15 neck of every wide_nt entry.
# For the neck (the last fixed high before the latest low, buy side): rise = bars from the low before it to it; drop = bars until price fell one zigzag size (0.5 ATR4) below it.
# Also the double bottom troughs. Output results/neck_shape.json. Run from the scratchpad (needs mkfull.py there).
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
ER = '/home/user/trade-app/research/studies/entry_review'
L = json.load(open(f'{ER}/results/wide_nt/labels.json')); C = {(c['te'], c['v']): c for c in json.load(open(f'{ER}/results/wide_nt/wide.json'))}
out = []
for e in L:
    c = C[(e['te'], e['v'])]; v, t0, te, a4 = e['v'], c['t0'], e['te'], c['a4']
    ie = MJ.searchsorted(te, 'right') - 1; a = max(0, MJ.searchsorted(t0 - 24 * 60)); zz = 0.5 * a4
    P = zigzag(a, ie, zz); Q = [p for p in P if p[0] == v]
    if not Q: continue
    q = Q[-1]; m, Lp = q[1], q[2]
    pl = [p for p in P if p[0] == -v and p[1] < m]
    rise = m - pl[-1][1] if pl else 99
    ext = Ml if v > 0 else Mh
    drop = next((k - m for k in range(m + 1, ie + 1) if v * (Lp - ext[k]) >= zz), 99)
    seg = ext[m + 1:ie]; b = float(seg.min() if v > 0 else seg.max()); bi = m + 1 + int(seg.argmin() if v > 0 else seg.argmax())
    out.append(dict(te=te, v=v, t0=t0, trig=e['trig'], mfe=e['mfe'], h1=(e['lab']['H1']['own'] or {}).get('n'), line=e['line'],
                    neck_t=int(MJ[m]), neck_p=float(Lp), rise=int(rise), drop=int(drop),
                    low1_t=int(MJ[pl[-1][1]]) if pl else None, low1_p=float(pl[-1][2]) if pl else None, low2_t=int(MJ[bi]), low2_p=b,
                    depth=round(v * (Lp - b) / a4, 2), a4=a4))
json.dump(out, open(f'{ER}/results/neck_shape.json', 'w'))
s1 = [x for x in out if x['rise'] <= 1 and x['drop'] <= 1]; s2 = [x for x in out if x['rise'] <= 2 and x['drop'] <= 2]
r = lambda X: f"{len(X)} 件 2R {sum(x['mfe'] >= 2 for x in X) / len(X):.0%}" if X else '0'
print('全部', r(out), '| 足1本の山', r(s1), '| 2本以内', r(s2))
for nm, f in (('ダウ転換', lambda x: 'ダブル' not in x['trig']), ('ダブル', lambda x: 'ダブル' in x['trig'])):
    X = [x for x in out if f(x)]; print(nm, r(X), '| 足1本', r([x for x in s1 if f(x)]), '| 2本以内', r([x for x in s2 if f(x)]))
X = [x for x in out if x['h1'] in (1, 2)]; print('1時間 1・2波', r(X), '| 足1本', r([x for x in X if x in s1]))
