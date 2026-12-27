# 12/27 (user: 「どこまで近づいたら反発とみなすか。今は離れすぎている気がする」): entries the standard (wide_ld, touch = within 0.3 ATR4 short of the line)
#  takes and TOUCHTOL=0 (wide_tt0: the pullback must reach the line) drops. Items EURUSD-WT0-*: 8 that reached 2R, 8 that did not. Run from the scratchpad.
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
A = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_ld/wide.json'))}
B = {(e['te'], e['v']) for e in json.load(open(f'{ER}/results/wide_tt0/wide.json'))}
D = sorted([e for k, e in A.items() if k not in B and yr(e['te']) not in HO and e.get('tdx') is not None and e['tdx'] > 0.05], key=lambda e: e['te'])
ok = [e for e in D if e['mfe'] >= 2]; ng = [e for e in D if e['mfe'] < 2]
print('外れた（線に届いていない）', len(D), '2R', len(ok))
P = ok[::max(1, len(ok) // 8)][:8] + ng[::max(1, len(ng) // 8)][:8]
res = lambda e: '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
strip = lambda s: re.sub(r'（[^）]*）', '', s).strip()
out = []
for i, e in enumerate(sorted(P, key=lambda e: e['te']), 1):
    x = item3(i, e); side = '買い' if e['v'] > 0 else '売り'
    pip = e['a4'] * 1e4
    x['marks'] = [m for m in x['marks'] if m.get('txt') != 'ここで入る'] + [
        dict(t=int(e['t0']), p=float(e['px'] - e['v'] * (e['ldx'] - e['tdx']) * e['a4']), txt='触れた扱い', vw=e['v']),
        dict(t=int(e['te']), p=float(e['px']), txt='ここで入る（線に届かず外れる）', vw=e['v'])]
    x['pts'] = [dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip(e['trig'])}）→ {res(e)}", s='g')]),
                dict(k='触れた所', c=[dict(t=f"{e['gnear']}・{dts(e['t0'])}・線の {e['tdx']:.2f} ATR4（約 {e['tdx'] * pip:.0f} pips）手前で止まった", s='w')]),
                dict(k='入る時の離れ', c=[dict(t=f"線から {e['ldx']:.1f} ATR4（約 {e['ldx'] * pip:.0f} pips）", s='g')]),
                dict(k='方向', c=[dict(t=strip(x['pts'][1]['c'][0]['t']).replace('ダウ ', ''), s='g')])]
    x['id'] = f"EURUSD-WT0-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; x['q'] = x['text'] = x['kind'] = '線に届かず外れる入り'
    out.append(x)
json.dump(out, open(f'{ER}/results/chk_tt0_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
