# 12/27 E1 (user: 「15分転換で入るのは固定。後の転換で追撃して入っているのは位置が悪い → スルーしてデータを取る。
#  入らなくなった中で、利益が残っていたもの・負けていたものをいくつか出して、チャートで見る」).
#  Base = results/wide_cd5r3 (standard: L2 lines + TLRUN=3), E1FIRST=1 = results/wide_e1f (only the first M15 turn of a pullback; later turns skipped).
#  Items EURUSD-WE1-*: entries the base takes and E1FIRST drops, in the same pullback (no new low) and 0.5 ATR4 or more past the first turn (10 that reached 2R, 10 that did not), with the first touch and the first M15 turn marked.
# Run from the scratchpad (the base lines are review/data = 6_confdraw2).
import os, json, glob
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d %H:%M')
BA = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_cd5r3/wide.json'))}
NB = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_e1f/wide.json'))}
SKP = {}
for fn_ in glob.glob(f'{SP}/wide_e1f/wide_*_skip.json'):
    for s_ in json.load(open(fn_)): SKP[(s_['t0'], s_['v'])] = s_
drop = sorted([e for k, e in BA.items() if k not in NB and yr(e['te']) not in HO], key=lambda e: e['te'])
add = [e for k, e in NB.items() if k not in BA and yr(e['te']) not in HO]
print('落ちた', len(drop), '2R', sum(e['mfe'] >= 2 for e in drop), '| 増えた', len(add), '| 見送った転換の記録あり', sum((e['t0'], e['v']) in SKP for e in drop))
X2 = {(r['te'], r['v']): r for r in json.load(open(f'{SP}/e1_drop2.json'))}   # e1an.py: newlow = a new pullback low after the first turn, dist = ATR4 past the first turn
CH = [e for e in drop if (e['te'], e['v']) in X2 and not X2[(e['te'], e['v'])]['newlow'] and X2[(e['te'], e['v'])]['dist'] >= 0.5]   # the same pullback, entered 0.5 ATR4 or more past the first turn = 追撃
print('追撃（同じ押し・0.5 ATR4 以上先）', len(CH))
ok = [e for e in CH if e['mfe'] >= 2]; ng = [e for e in CH if e['mfe'] < 2]
P = ok[::max(1, len(ok) // 10)][:10] + ng[::max(1, len(ng) // 10)][:10]
res = lambda e: '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
out = []
for i, e in enumerate(sorted(P, key=lambda e: e['te']), 1):
    x = item3(i, e); s = SKP.get((e['t0'], e['v']))
    i1 = MJ.searchsorted(s['first_te'], 'right') - 1 if s else None
    x['marks'] = [dict(t=int(e['te']), p=float(e['px']), txt='今はここで入る（後の転換）', vw=e['v'])]
    if s: x['marks'] += [dict(t=int(s['first_t0']), p=float((Ml if e['v'] > 0 else Mh)[MJ.searchsorted(s['first_t0'], 'right') - 1]), txt='最初に触れた', vw=-e['v']),
                         dict(t=int(s['first_te']), p=float(Mc[i1]), txt='最初の M15 転換（ここで判断）', vw=e['v'])]
    x['pts'] = [dict(k='今', c=[dict(t=f"{dts(e['te'])} に入る（{e['trig']}）→ {res(e)}", s='g')]),
                dict(k='最初の転換', c=[dict(t=(f"{dts(s['first_te'])}（{s['first_trig']}）。この時は入らなかった → 新しい決まりでは、この押しはスルー" if s else '記録なし'), s='w')]),
                dict(k='遅れ', c=[dict(t=(f"{(e['te'] - s['first_te']) / 60:.1f} 時間・{abs(e['px'] - float(Mc[i1])) / e['a4']:.2f} ATR4" if s else '-'), s='g')])] + x['pts'][1:]
    x['id'] = f"EURUSD-WE1-{dts(e['te']).replace(' ', '-').replace(':', '')}"; x['q'] = x['text'] = x['kind'] = '後の転換で入っていた所'
    out.append(x)
json.dump(out, open(f'{ER}/results/chk_e1_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
