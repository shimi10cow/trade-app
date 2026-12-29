# 12/28 EURUSD-PB-* (user: 「まず押しのチャート作成して、カウントできているか見るわ」): H1 charts of the pullback count since the H1 20/75 cross (h1ma.py, way C),
#  20 entries of results/wide_std, not in the kept years, spread over the count (1・2・3・4〜5・6 以上) and time.
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, numpy as np
ER = '/home/user/trade-app/research/studies/entry_review'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year
EW = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_std/wide.json'))}
MAJ = json.load(open(f'{ER}/results/wide_std/h1ma.json'))
_m = pd.read_pickle('EURUSD_long_server.pkl'); _H = _m.resample('1h').agg({'c': 'last'}).dropna()
from rvlib import server_to_jst_min
_HJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(_H.index)) + 60); _M20 = _H.c.rolling(20).mean().values
grp = lambda n: '押し 1 回目' if n == 1 else '押し 2 回目' if n == 2 else '押し 3 回目' if n == 3 else '押し 4〜5 回目' if n <= 5 else '押し 6 回目以上'
WANT = {'押し 1 回目': 4, '押し 2 回目': 4, '押し 3 回目': 4, '押し 4〜5 回目': 4, '押し 6 回目以上': 4}
pool = {}
for k, m in MAJ.items():
    te, v = map(int, k.split(',')); e = EW.get((te, v))
    if not e or not m.get('pba') or yr(te) in (2008, 2015, 2020): continue
    pool.setdefault(grp(m['pba']), []).append((te, v))
pick = []
for g, n in WANT.items():
    L = sorted(pool.get(g, [])); idx = np.linspace(0, len(L) - 1, n).round().astype(int) if L else []
    pick += [(g, L[i]) for i in dict.fromkeys(idx)]
out = []
for i, (g, (te, v)) in enumerate(pick, 1):
    e = EW[(te, v)]; m = MAJ[f'{te},{v}']; it = item3(i, e); side = '買い' if v > 0 else '売り'
    it['marks'] = [x for x in it['marks'] if 'ここで入る' in x.get('txt', '')]
    lo = '安値' if v > 0 else '高値'
    k = _HJ.searchsorted(m['cx'], 'left'); it['marks'].append(dict(t=int(m['cx'] - 60), p=float(_M20[k]), txt='クロス', tf='H1', w=1))
    for j, p in enumerate(m['pbx'], 1):
        it['marks'].append(dict(t=int(p['t']), p=p['p'], txt=f'押し {j}', tf='H1', w=1, hl=-v))
        it['marks'].append(dict(t=int(p['tb'] - 60), p=p['hi'], txt=f'{j} の後の高値更新' if v > 0 else f'{j} の後の安値更新', tf='H1', w=1, hl=v))
    it['marks'].append(dict(t=int(m['cur']['i'] - 60), p=m['cur']['p'], txt=f"今の押し（{m['pba']} 回目）", tf='H1', w=1, hl=-v))
    res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
    it['pts'] = [dict(k='組', c=[dict(t=g, s='w')]),
                 dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side} → {res}", s='g')]),
                 dict(k='数え', c=[dict(t=f"クロスから {m['nb']} 本・押し {m['pba']} 回目（前の押し {len(m['pbx'])} 回＋今の押し）", s='g')]),
                 dict(k='深さ', c=[dict(t='・'.join(f'{j}：{d}' for j, d in enumerate(m['dep'], 1)), s='g')]),
                 dict(k='75 の傾き', c=[dict(t=f"5 本前から {m['sl']:+.2f}・10 本前から {m['sl10']:+.2f}（1時間 ATR、入る向きが +）", s='g')]),
                 dict(k='数え方', c=[dict(t=f"クロスの後の 1時間のダウの{lo}を数える。その前の{'高値' if v > 0 else '安値'}を 1時間の終値で越えたら 1 回と確定。今の押しを足す", s='n')])]
    it['ln']['tf'] = 'H1'
    it['id'] = f"EURUSD-PB-{pd.Timestamp(int(te) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['q'] = it['text'] = it['kind'] = g
    out.append(it)
json.dump(out, open(f'{ER}/results/chk_pb_20261229.json', 'w'), ensure_ascii=False); print('出す', len(out), {g: sum(x['kind'] == g for x in out) for g in WANT})
