# 12/26 (user, option A): as-known-then check items. Each item = one moment (the purple line, chart cut there by replay).
# Points: the count as it could be known at that moment (vnow, same rules as v2) — 「n（途中）」 = the record still running,
# 「n（なら）」 = the pullback so far (it becomes wave n only if the next push counts). Faint 「後n」: the final count (hindsight v2).
# The question also gives the higher timeframes' state at that moment (the big picture: 「日足の 3 波の中」 etc.).
# usage: python3 mknow.py picks.json   (picks: [[tf, 'YYYY-MM-DD HH:MM', note], ...])
import os, sys, json, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vnow, paths
RV = os.environ.get('REVIEW_DATA', os.path.join(paths.OUT, 'check_EURUSD.json'))
VW = {1: '買い', -1: '売り'}
TFJ = {'W1': '週足', 'D1': '日足', 'H4': '4時間足', 'H1': '1時間足'}
SPAN = {'W1': 3 * 365, 'D1': 400, 'H4': 50, 'H1': 12}           # days of chart before the moment (at most)
HOLD = (2008, 2015, 2020)
jm = lambda s: int((pd.Timestamp(s) - pd.Timestamp(0)) // pd.Timedelta('1min'))
d = lambda t, n=10: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')[:n]
num = lambda s: int(''.join(ch for ch in s if ch.isdigit()) or 0)
HM = {tf: json.load(open(f'{paths.OUT}/vwave_{tf}.json')) for tf in TFJ}
def state(ms, v):
    mv = [m for m in ms if m['vw'] == v]
    run = [m for m in mv if m['txt'].endswith('（途中）')]; nar = [m for m in mv if m['txt'].endswith('（なら）')]
    if not run: return '起点のあと'
    n = num(run[-1]['txt'])
    return f'{n + 1} 波の押し中' if nar and nar[-1]['t'] >= run[-1]['t'] else f'{n} 波の途中'
def context(S, upto):
    out = []
    for tf in ('W1', 'D1', 'H4', 'H1'):
        if tf == upto: break
        out.append(f"{TFJ[tf]}＝買い {state(S[tf], 1)}・売り {state(S[tf], -1)}")
    return ' ／ '.join(out)
def build(picks, tag):
    look = []
    for tf, ts, note, fv in picks:
        now = jm(ts); assert pd.Timestamp(now * 60, unit='s').year not in HOLD
        S = vnow.snapshot(now); a = now - SPAN[tf] * 1440; ms = []
        fo = next((m['t'] for m in reversed(S[tf]) if m['vw'] == fv and m['txt'] == '起点'), None)
        if fo is not None and now - 3 * SPAN[tf] * 1440 <= fo < a: a = fo     # widen to the asked view's 起点 when it is not far
        for v in (1, -1):
            mv = [m for m in S[tf] if m['vw'] == v and a <= m['t'] <= now]
            i = next((k for k, m in enumerate(mv) if m['txt'] == '起点'), None)
            if i is not None: ms += mv[i:]
            elif v == fv:      # the view asked about runs from a 起点 before the chart: show what is inside, and say where it starts
                o = next((m for m in reversed([m for m in S[tf] if m['vw'] == v and m['t'] < a]) if m['txt'] == '起点'), None)
                ms += mv
                if o: note = f"（{VW[v]}目線は {d(o['t'])} の起点から数えていて、この時点は {state(S[tf], v)}" + ("。チャートの外なので点は出ていない）" if not mv else "）") + note
        ms.sort(key=lambda m: m['t'])
        if not ms: print('skip', tf, ts); continue
        s = min(m['t'] for m in ms)
        gh = [dict(t=m['t'], p=m['p'], txt=m['txt'], vw=m['vw']) for m in HM[tf] if s - 1 <= m['t'] <= now and not m['txt'].endswith('（途中）')]
        cx = context(S, tf)
        q = (f"【{TFJ[tf]}・この時点 {d(now, 16)}】紫の線の時点で分かることだけで数えた点（決まりは v2 と同じ）。"
             f"「途中」＝まだ伸びている波、「なら」＝今の押し（次の更新が波になればこの番号）。薄い「後」＝あとから見た数え。"
             f"この時点で、あなたならどう数える？違う点は動かす・消す・足す。" + (f"（この時点の上の足：{cx}）" if cx else '') + (f"【見てほしい所】{note}" if note else ''))
        look.append({'id': f'EURUSD-DWN{tag}-{tf}-{d(now, 16).replace(" ", "-").replace(":", "")}', 't': now, 's': 1, 'when': d(s), 'kind': f'{TFJ[tf]}（この時点）', 'q': q,
                     'text': 'この時点の数え', 'items': [], 'marks': [dict(t=m['t'], p=m['p'], txt=m['txt'], vw=m['vw']) for m in ms], 'ghost': gh, 'lns': [],
                     'pts': [{'k': '質問', 'c': [{'t': q, 's': 'w'}]}],
                     'ln': {'ta': now, 'pa': 0, 'tb': now, 'pb': 0, 't0': now, 't1': now, 'br': 0, 'pk': '-', 'tf': tf, 'dow': True, 'span': (now - s) // 1440 + 3}})
        print(tf, ts, len(ms), cx[:80], '|', ' '.join(f"{d(m['t'])[2:]}{'買' if m['vw'] > 0 else '売'}{m['txt']}" for m in ms[-8:]))
    return look
if __name__ == '__main__':
    P = json.load(open(sys.argv[1])); tag = sys.argv[2] if len(sys.argv) > 2 else '1'
    look = build(P, tag)
    c = json.load(open(RV)) if os.path.exists(RV) else {}; c['look'] = look; c['at'] = '2026-12-26'
    json.dump(c, open(RV, 'w'), ensure_ascii=False); print(len(look))
