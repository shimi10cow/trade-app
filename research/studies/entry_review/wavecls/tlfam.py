# 12/27 (user: 「最初、角度が緩い水平に近めのラインで引いていた。トレンドが伸びた。角度を急にした。その急なやつをブレイクしてきた。じゃあ角度緩い方に
# ぶつかった。これをエントリーすべきかはケースバイケース。この判定をしたい。急なやつをブレイクしてきた点を次のラインの引く対象にしていいのかは、
# 転換が起きているか（ABC や 1・2・3 波）かな。全体設計して」 → 「OK、それで作って」).
# Stage 1 of that design: name every 推進TL touch of the wide population (standard = LVFIX=1, M15TL=0, results/{WB}/).
#   pos   立場: 1本だけ (no other same-direction line of that TF alive at the touch), 一番新しい (older ones still alive), 緩い方・急な線は割れた (a newer, steeper
#         same-direction line was drawn after this one and was broken before the touch), 緩い方・急な線は生きている.
#   stage what happened against the line: a counter move (buy line: down) that started after this line's 2nd point (gentle line: after the
#         steep line's 2nd point) and was confirmed before the touch.
#         A 転換なし, B 下の足だけ転換 (the next lower TF's Dow turned the other way), C 線の足で 1波 (the line's own TF Dow turned: counter wave 1,
#         maybe its pullback 2), D 1・2・3波 (counter waves 3-4), E それ以上 (5+). Counter waves = 1 + the line TF's Dow pivots after the counter
#         move's origin, confirmed before the touch, cut when the main direction turned back.
#   skip  飛ばした点: the line TF's same-kind Dow pivots strictly between the line's two points (buy line: lows).
#   age   (touch − 2nd point) / (2nd point − 1st point);  run = how far price went from the line since the 2nd point (ATR4).
#   q2    for this line: was its 2nd point made after an earlier same-direction line broke (the 'break point used for the next line'), and the stage then.
# Output results/tl_family.json and results/tl_family.md. Run from the scratchpad.
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import numpy as np, datetime
ER = '/home/user/trade-app/research/studies/entry_review'; WB = os.environ.get('WB', 'wide_lv')   # 12/27: the base population folder
L = json.load(open(f'{ER}/results/{WB}/labels.json')); C = {(c['te'], c['v']): c for c in json.load(open(f'{ER}/results/{WB}/wide.json'))}
DWF = {tf: json.load(open(f'review/data/dow_EURUSD_{tf}.json')) for tf in ('M15', 'H1', 'H4', 'D1')}
LO = {'D1': 'H4', 'H4': 'H1', 'H1': 'M15'}
slope = lambda r: (r[5] - r[3]) / max(1, r[4] - r[2])

def cstage(tf, v, w0, t):
    """the counter move (against a v line) that started after w0 (its origin) and was confirmed by t, on the line's TF, else the lower TF.
    w0 = the line's 2nd point (for a gentle line under a broken steep one: the steep line's 2nd point, since the counter move is what broke it)"""
    st = DWF[tf]['st']; piv = DWF[tf]['piv']
    T = [s for s in st if s[1] == -v and s[3] > w0 and s[0] <= t]
    if T:
        s = T[0]; o = s[3]
        back = [b for b in st if b[1] == v and b[0] > s[0] and b[0] <= t]; tend = back[0][0] if back else t
        n = 1 + sum(1 for p in piv if p[2] > o and p[4] <= tend)
        return ('C 線の足で1波' if n <= 2 else 'D 1・2・3波' if n <= 4 else 'E それ以上'), n, int(o)
    lo = [s for s in DWF[LO[tf]]['st'] if s[1] == -v and s[3] > w0 and s[0] <= t]
    if lo: return 'B 下の足だけ転換', 0, int(lo[0][3])
    return 'A 転換なし', 0, None

out = []
for e in L:
    c = C[(e['te'], e['v'])]; v, t0, te, a4 = c['v'], c['t0'], c['te'], c['a4']
    if '推進TL' not in e['line']: continue
    i0 = MJ.searchsorted(t0, 'right') - 1; x = (Ml if v > 0 else Mh)[i0 - 3:i0 + 1]; x = float(x.min() if v > 0 else x.max())
    for g in grounds(v, t0, x, a4):
        if g[0] != 'tl': continue
        r = g[3]; tf = g[1].split()[-1]
        fam = [s for s in PT[tf] if s is not r and s[6] == v and s[0] <= t0]
        newer = [s for s in fam if s[0] > r[0] and v * slope(s) > v * slope(r)]
        nb = [s for s in newer if s[7] and s[7] <= t0]
        if nb: pos = '緩い方・急な線は割れた'; s_ = max(nb, key=lambda s: s[7]); w0 = s_[4]
        elif newer: pos = '緩い方・急な線は生きている'; s_ = max(newer, key=lambda s: s[0]); w0 = r[4]
        elif any(s[0] < r[0] and s[1] > t0 and not (s[7] and s[7] <= t0) for s in fam): pos = '一番新しい'; s_ = None; w0 = r[4]   # an older line still alive at the touch
        else: pos = '1本だけ'; s_ = None; w0 = r[4]
        sg, n, org = cstage(tf, v, w0, t0)
        piv = DWF[tf]['piv']; skip = sum(1 for p in piv if p[1] == -v and r[2] < p[2] < r[4])
        k0, k1 = MJ.searchsorted(r[4]), MJ.searchsorted(t0, 'right')
        ext = (Mh[k0:k1].max() if v > 0 else Ml[k0:k1].min()) if k1 > k0 else x
        run = float(v * (ext - lv_at(r, t0)) / a4)
        prev = [s for s in PT[tf] if s is not r and s[6] == v and s[7] and r[2] < s[7] < r[4]]
        if prev: p_ = max(prev, key=lambda s: s[7]); q2 = dict(used=True, stage=cstage(tf, v, p_[4], r[4])[0], steep=[int(p_[2]), float(p_[3]), int(p_[4]), float(p_[5])], brk=int(p_[7]))
        else: q2 = dict(used=False)
        out.append(dict(te=te, v=v, tf=tf, mfe=e['mfe'], h1=(e['lab']['H1']['own'] or {}).get('n'), t0=int(t0), pos=pos, stage=sg, n=n, org=org, skip=skip,
                        age=round((t0 - r[4]) / max(1, r[4] - r[2]), 2), run=round(run, 2), ta=int(r[2]), pa=float(r[3]), tb=int(r[4]), pb=float(r[5]),
                        steep=[int(s_[2]), float(s_[3]), int(s_[4]), float(s_[5])] if s_ else None, sbrk=int(s_[7]) if s_ and s_[7] else None, w0=int(w0), q2=q2))
json.dump(out, open(f'{ER}/results/tl_family.json', 'w'), ensure_ascii=False)
yr = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC).year
def r2(X):
    if not X: return '0 | | '
    E = [x for x in X if yr(x['te']) % 2 == 0]; O = [x for x in X if yr(x['te']) % 2 == 1]
    f = lambda Y: f"{sum(x['mfe'] >= 2 for x in Y) / len(Y):.0%}" if Y else '-'
    return f"{len(X)}{'（参考）' if len(X) < 20 else ''} | {f(X)} | {f(E)}・{f(O)}"
P = ['1本だけ', '一番新しい', '緩い方・急な線は割れた', '緩い方・急な線は生きている']; S = ['A 転換なし', 'B 下の足だけ転換', 'C 線の足で1波', 'D 1・2・3波', 'E それ以上']
md = ['# 推進TL の場面の表（12/27、広い母集団 wide_lv、線ごとの触れ）', '', '2R は「2R まで伸びたか」。偶・奇は偶数年・奇数年。20 件未満は参考。', '']
for tf in ('D1', 'H4', 'H1'):
    X = [x for x in out if x['tf'] == tf]
    md += [f'## {tf}（{len(X)}）', '', '### 立場 × 転換の段階', '', '| 立場 | 段階 | 件数 | 2R | 偶・奇 |', '|---|---|---|---|---|']
    for p in P:
        for s in S:
            Y = [x for x in X if x['pos'] == p and x['stage'] == s]
            if Y: md.append(f'| {p} | {s} | {r2(Y)} |')
    md += ['', '### 飛ばした点', '', '| 飛ばし | 件数 | 2R | 偶・奇 |', '|---|---|---|---|']
    for nm, f in (('0', lambda x: x['skip'] == 0), ('1', lambda x: x['skip'] == 1), ('2', lambda x: x['skip'] == 2), ('3 以上', lambda x: x['skip'] >= 3)):
        md.append(f'| {nm} | {r2([x for x in X if f(x)])} |')
    md += ['', '### 古さ（2 点目から触れるまで ÷ 2 点の間）', '', '| 古さ | 件数 | 2R | 偶・奇 |', '|---|---|---|---|']
    for nm, f in (('1 倍まで', lambda x: x['age'] <= 1), ('1〜3 倍', lambda x: 1 < x['age'] <= 3), ('3 倍より上', lambda x: x['age'] > 3)):
        md.append(f'| {nm} | {r2([x for x in X if f(x)])} |')
    md += ['', '### 線から離れた量（2 点目の後の一番伸びた所、ATR4）', '', '| 離れ | 件数 | 2R | 偶・奇 |', '|---|---|---|---|']
    for nm, f in (('3 まで', lambda x: x['run'] <= 3), ('3〜6', lambda x: 3 < x['run'] <= 6), ('6 より上', lambda x: x['run'] > 6)):
        md.append(f'| {nm} | {r2([x for x in X if f(x)])} |')
    md += ['', '### 問い 2：急な線が割れた後の点を 2 点目にした線', '', '| 段階（割れてから 2 点目まで） | 件数 | 2R | 偶・奇 |', '|---|---|---|---|']
    md.append(f"| 使っていない | {r2([x for x in X if not x['q2']['used']])} |")
    for s in S:
        Y = [x for x in X if x['q2']['used'] and x['q2']['stage'] == s]
        if Y: md.append(f'| {s} | {r2(Y)} |')
    md.append('')
open(f'{ER}/results/tl_family.md', 'w').write('\n'.join(md)); print('\n'.join(md))
