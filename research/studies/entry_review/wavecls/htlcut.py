"""1/2 決め（あなた「はい」）：上位足の線の切りを、全部の入りの共通の決まりにする（旗 HTLCUT=1、旗なしは今まで通り＝切らない）。
切り：H4・日足の自動の線（ページの ptl_/ctl_ と同じ線）で、入りと逆に傾く線（買いなら下がる線）、入りまでに 2 点目が引けていて、入りの時にまだ割れていない線が、
入りの値段から入りの向きに −0.3R〜2R（HTLR、既定 2）にあれば入らない。A2b（1/1）と同じ考え：2R の手前で反発を食らう所は取れない。
使い方：from htlcut import keep; L = [e for e in L if keep(e)]（e は all.json の入り、_s に通貨名）。"""
import json, os
SP = os.environ.get('HTLSP', '/tmp/claude-0/s/784052288241/scratchpad/review/data/')
ON = os.environ.get('HTLCUT', '0') == '1'; XR = float(os.environ.get('HTLR', '2'))
_LN = {}
def _lines(s):
    if s not in _LN:
        P = json.load(open(f'{SP}ptl_{s}.json')); Q = json.load(open(f'{SP}ctl_{s}.json')); _LN[s] = {tf: P.get(tf, []) + Q.get(tf, []) for tf in ('H4', 'D1')}
    return _LN[s]
def dist(e, tf):
    """入りの値段から、入りの向きに一番近い逆の線までの距離（R）。なければ None。"""
    v, te, px, R = e['v'], e['te'], e['px'], e['R']; best = None
    for x in _lines(e['_s'])[tf]:
        if x[4] == x[2] or x[4] > te or v * (x[5] - x[3]) >= 0 or (x[7] and x[7] <= te): continue
        d = v * (x[3] + (x[5] - x[3]) * (te - x[2]) / (x[4] - x[2]) - px) / R
        if d >= -0.3 and (best is None or d < best): best = d
    return best
def hit(e):
    ds = [d for d in (dist(e, 'D1'), dist(e, 'H4')) if d is not None]
    return bool(ds) and min(ds) < XR
def keep(e): return not (ON and hit(e))
