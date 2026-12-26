# 12/26 (user: 「欲しい所でダウの点が取れていない」): a local copy of env_recognition/pivots.pivot_events with one fix (PIVFIX=1).
# The shared pivots.py is not changed (it is used elsewhere).
# Bug: when one bar makes both the high and the low (an outside bar, e.g. D1 2016-06-24 Brexit: bearish, high first), the high is
# confirmed on that bar, and then the low on the same bar can never be confirmed (guard 'ei > last'), until price goes below it —
# D1 had no Dow point from 2016-06-24 to 2016-10-25. Fix: the opposite extreme on the same bar may confirm, when the bar's colour
# says it came second (bearish bar: high then low; bullish bar: low then high).
import numpy as np, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'env_recognition'))
import pivots as PV
def pivot_events(df, tf=None, start=60, th=None, outside_bar=True):
    o = df['o'].to_numpy(float); h, l, c = (df[z].to_numpy(float) for z in ('h', 'l', 'c'))
    if th is None: _, th = PV.indicators(df, tf)
    direction = 0; ei = start; ep = c[start]; last = -1; ps = []; ev = []
    def emit(action, p, i): ev.append(dict(action=action, id=p['id'], kind=p['kind'], idx=p['idx'], price=p['price'], available_idx=i))
    def same_ok(kind):   # the extreme sits on the bar of the last pivot: allowed only if it came second on that bar
        return ei == last and ps and ps[-1]['idx'] == ei and ((kind == 'lo' and c[ei] < o[ei]) or (kind == 'hi' and c[ei] >= o[ei]))
    for i in range(start + 1, len(df)):
        t = th[i]
        if direction == 0:
            if h[i] > c[start] + t: direction, ei, ep = 1, i, h[i]
            elif l[i] < c[start] - t: direction, ei, ep = -1, i, l[i]
            continue
        if direction == 1:
            if h[i] >= ep: ep, ei = h[i], i
            if i > ei and ep - l[i] >= t and (ei > last or same_ok('hi')):
                p = dict(id=len(ps), kind='hi', idx=int(ei), price=float(h[ei])); ps.append(p); emit('confirm', p, i)
                last, direction, ei, ep = ei, -1, i, l[i]
        else:
            if l[i] <= ep: ep, ei = l[i], i
            if i > ei and h[i] - ep >= t and (ei > last or same_ok('lo')):
                p = dict(id=len(ps), kind='lo', idx=int(ei), price=float(l[ei])); ps.append(p); emit('confirm', p, i)
                last, direction, ei, ep = ei, 1, i, h[i]
        if outside_bar and ps:
            if direction == -1 and ei == i and ps[-1]['kind'] == 'hi' and h[i] > ps[-1]['price'] and c[i] >= o[i]:
                p = dict(id=len(ps), kind='lo', idx=int(i), price=float(l[i])); ps.append(p); emit('confirm', p, i)
                last, direction, ei, ep = i, 1, i, h[i]; continue
            if direction == 1 and ei == i and ps[-1]['kind'] == 'lo' and l[i] < ps[-1]['price'] and c[i] < o[i]:
                p = dict(id=len(ps), kind='hi', idx=int(i), price=float(h[i])); ps.append(p); emit('confirm', p, i)
                last, direction, ei, ep = i, -1, i, l[i]; continue
        if ps and direction == -1 and ps[-1]['kind'] == 'hi' and h[i] > ps[-1]['price']:
            p = ps[-1]; p['idx'] = i; p['price'] = float(h[i]); emit('relocate', p, i); last, ei, ep = i, i, l[i]
        elif ps and direction == 1 and ps[-1]['kind'] == 'lo' and l[i] < ps[-1]['price']:
            p = ps[-1]; p['idx'] = i; p['price'] = float(l[i]); emit('relocate', p, i); last, ei, ep = i, i, h[i]
    return ev
