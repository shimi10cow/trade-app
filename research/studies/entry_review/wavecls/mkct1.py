# 12/27 E1 part 2 (user: 「その 1、2 で進めて」): M15 triggers the code did not take because 「1時間（4H）の調整TL がまだ割れていない」, while you saw
#  the conditions as met (1時間 03-11-05). Items EURUSD-WC1-*: the blocking correction TL, the trigger that was not taken, and the later entry.
#  Base = results/wide_t15s (the standard: TOUCH15 + TRIGSAME), log = wide_t15s/*_diag.json. Run from the scratchpad.
import os, json, glob
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; SPD = '/tmp/claude-0/s/784052288241/scratchpad'
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
E = json.load(open(f'{ER}/results/wide_t15s/wide.json'))
LOG = []
for fn_ in glob.glob(f'{SPD}/wide_t15s/wide_*_diag.json'): LOG += json.load(open(fn_))['log']
CTL = json.load(open(f'{SPD}/review/data/ctl_EURUSD.json')); BK = {'H4': 5 * 1440, 'H1': 2 * 1440}
TFN = {'H4': '4H', 'H1': '1時間'}
res = lambda e: '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
C = []
for r in LOG:
    if r['ok'] or '調整TL' not in r['why'] or yr(r['te']) in HO: continue
    tf = 'H1' if '1時間' in r['why'] else 'H4'
    nx = [e for e in E if e['v'] == r['v'] and r['te'] < e['te'] <= r['te'] + 2 * 1440]
    if not nx: continue
    bl = [c for c in CTL[tf] if c[6] == r['v'] and c[0] <= r['te'] < c[1] and (not c[7] or c[7] > r['te']) and c[2] >= r['t0'] - BK[tf]]
    if bl: C.append((r, tf, nx[0], bl))
print('調整TL で入れなかったきっかけ（後で入った）', len(C), '| 1時間', sum(c[1] == 'H1' for c in C), '・4H', sum(c[1] == 'H4' for c in C))
seen = set(); P = []
for c in sorted(C, key=lambda c: c[0]['te']):
    if c[2]['te'] in seen: continue
    seen.add(c[2]['te']); P.append(c)
P = P[::max(1, len(P) // 12)][:12]
key = int(pd.Timestamp('2003-11-05 17:30').value // 60_000_000_000)
P = [c for c in C if c[0]['te'] == key][:1] + [c for c in P if c[0]['te'] != key]
out = []
for i, (r, tf, e, bl) in enumerate(P, 1):
    x = item3(i, e); side = '買い' if e['v'] > 0 else '売り'
    k_ = MJ.searchsorted(r['te'], 'right') - 1
    x['marks'] = [m for m in x['marks'] if m.get('txt') != 'ここで入る'] + [
        dict(t=int(r['te']), p=float(Mc[k_]), txt='ここで入れなかった', vw=e['v']), dict(t=int(e['te']), p=float(e['px']), txt='今はここで入る', vw=e['v'])]
    for c in bl[:2]:
        x['lns'].append(dict(n=len(x['lns']) + 1, k='ctl', tf=tf, ta=int(c[2]), pa=float(c[3]), tb=int(c[4]), pb=float(c[5]), t0=int(c[0]), t1=int(c[1]), br=int(c[7] or 0), lab=f'{TFN[tf]} 調整TL（邪魔した線）'))
    c = bl[0]
    x['pts'] = [dict(k='入れなかった', c=[dict(t=f"{dts(r['te'])} {side}（{r['trig']}）。理由：{TFN[tf]} の調整TL がまだ割れていない", s='w')]),
                dict(k='邪魔した線', c=[dict(t=f"{TFN[tf]} 調整TL：{dts(c[2])} → {dts(c[4])}・" + (f"割れた {dts(c[7])}" if c[7] else 'まだ割れていない'), s='g')]),
                dict(k='今の入り', c=[dict(t=f"{dts(e['te'])}（{e['trig']}）→ {res(e)}", s='g')]),
                dict(k='根拠', c=[dict(t=e['line'], s='g')])]
    x['id'] = f"EURUSD-WC1-{pd.Timestamp(int(r['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; x['q'] = x['text'] = x['kind'] = f'{TFN[tf]} 調整TL で入れなかった所'
    out.append(x)
json.dump(out, open(f'{ER}/results/chk_ct1_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
