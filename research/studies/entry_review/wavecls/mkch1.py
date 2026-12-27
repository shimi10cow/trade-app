# 12/27 (user: 「追撃スルーでピックアップしたところを、まずチャートで確認したい」): entries the standard (wide_t15s) takes and CHASE=1 (wide_ch1) drops.
#  Each M15 trigger is shown with the ground IT touched (12/27 WC1 lesson: the trigger and the entry can sit on different grounds — show both).
#  Items EURUSD-WH1-*: 8 that reached 2R, 8 that did not. Run from the scratchpad.
import os, json, glob, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; SPD = '/tmp/claude-0/s/784052288241/scratchpad'
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
A = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_t15s/wide.json'))}
B = {(e['te'], e['v']) for e in json.load(open(f'{ER}/results/wide_ch1/wide.json'))}
LOG = {}; PRE = {}
for fn_ in glob.glob(f'{SPD}/wide_t15s/wide_*_diag.json'):
    d_ = json.load(open(fn_)); PRE.update(d_['pre'])
    for r in d_['log']: LOG[(r['te'], r['v'])] = r
D = sorted([e for k, e in A.items() if k not in B and yr(e['te']) not in HO], key=lambda e: e['te'])
ok = [e for e in D if e['mfe'] >= 2]; ng = [e for e in D if e['mfe'] < 2]
print('外れた', len(D), '2R 届いた', len(ok))
P = ok[::max(1, len(ok) // 8)][:8] + ng[::max(1, len(ng) // 8)][:8]
res = lambda e: '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
strip = lambda s: re.sub(r'（[^）]*）', '', s).strip()
out = []
for i, e in enumerate(sorted(P, key=lambda e: e['te']), 1):
    x = item3(i, e); v = e['v']; side = '買い' if v > 0 else '売り'
    # the triggers CHASE compares with: those the touches of the last 12 h produced (LOG) + neck breaks since 1 h before this touch (PRE)
    pre = {r['te']: [r['te'], r['trig']] for r in LOG.values() if r['v'] == v and e['t0'] - 12 * 60 <= r['te'] < e['te']}
    pre.update({p[0]: p for p in PRE.get(f"{e['te']}_{v}", []) if e['t0'] - 60 <= p[0] < e['te'] and p[0] not in pre})
    pre = [pre[k] for k in sorted(pre)]
    x['marks'] = [m for m in x['marks'] if m.get('txt') != 'ここで入る'] + [dict(t=int(e['te']), p=float(e['px']), txt='今はここで入る（追撃で外れる）', vw=v)]
    pts = [dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip(e['trig'])}）→ {res(e)}・根拠 {e['line']}", s='g')])]
    i1 = MJ.searchsorted(e['te'], 'right') - 1
    for j, p in enumerate(pre[:3], 1):
        k_ = MJ.searchsorted(p[0], 'right') - 1; r = LOG.get((p[0], v)); dist = v * (Mc[i1] - Mc[k_]) / e['a4']
        x['marks'].append(dict(t=int(p[0]), p=float(Mc[k_]), txt=f'きっかけ{j}', vw=v))
        g = f"触れた所 {r['line']}・" + ('入った' if r['ok'] else f"入らなかった：{r['why']}") if r else '触れる前の転換'
        pts.append(dict(k=f'きっかけ{j}', c=[dict(t=f"{dts(p[0])} {strip(p[1])}・入りより {dist:.1f} ATR4 手前・{g}", s='w')]))
    if not pre: pts.append(dict(k='きっかけ1', c=[dict(t='触れた 1 時間前から後のネック越え（この記録には時刻が残っていない。次の計算で残す）', s='w')]))
    pts += [dict(k='方向', c=[dict(t=strip(x['pts'][1]['c'][0]['t']).replace('ダウ ', ''), s='g')])]
    x['pts'] = pts
    x['id'] = f"EURUSD-WH1-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; x['q'] = x['text'] = x['kind'] = '追撃で外れる入り'
    out.append(x)
json.dump(out, open(f'{ER}/results/chk_ch1_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
