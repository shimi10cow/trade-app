# 12/27 EURUSD-DB-* items from db_pick.json (dbpick.py): relaxed W (DBN=3) outside the 11/15 W, with 谷1・谷2・ネック drawn on H4.
#  Run from the scratchpad (mkfull.py).
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys, numpy as np
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime
ER = '/home/user/trade-app/research/studies/entry_review'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
E = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_dbr/wide.json'))}
strip_ = lambda s: re.sub(r'（[^）]*）', '', s).strip()
cl = lambda s: re.sub(r'ダブルボトムのネック\|[^・]*', 'ダブルボトムのネック', s)
pt = lambda t: int(t if pagetime.usdst(t) else t + 60)
out = []
for i, pk in enumerate(json.load(open(f'{ER}/results/db_pick' + os.environ.get('N50', '') + '.json')), 1):
    e = dict(E[(pk['te'], pk['v'])]); e['line'] = cl(e['line']); e['kinds'] = [cl(k) for k in e['kinds']]
    it = item3(i, e); side = '買い' if e['v'] > 0 else '売り'; v = e['v']
    it['marks'] = [m for m in it['marks'] if 'ここで入る' in m.get('txt', '')]
    for wtf, ms in pk['M'].items():
        for m in ms:
            vv = m['vw']; nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
            it['marks'].append(dict(t=pt(m['t']), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf=wtf, w=1, hl=hl))
    lo = {int(r[2]): float(r[3]) for r in P4 if r[1] == -v and int(r[2]) in (pk['ta'], pk['tb'])}
    ka, kb = HJ.searchsorted(pk['ta']), HJ.searchsorted(pk['tb']); seg = (Hh if v > 0 else Hl)[ka:kb + 1]; jn = int(np.argmax(seg) if v > 0 else np.argmin(seg)); nk_ = float(seg[jn])
    for t_, nm_ in ((pk['ta'], '谷1'), (pk['tb'], '谷2')):
        if t_ in lo: it['marks'].append(dict(t=pt(t_), p=lo[t_], txt=nm_ if v > 0 else nm_.replace('谷', '山'), vw=v, tf='H4', w=2, hl=-v))
    it['marks'].append(dict(t=pt(int(HJ[ka + jn])), p=nk_, txt='ネック', vw=v, tf='H4', w=2, hl=v))
    res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
    it['pts'] = [dict(k='組', c=[dict(t=pk['g'], s='w')]),
                 dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip_(e['trig'])}）→ {res}", s='g')]),
                 dict(k='形', c=[dict(t=f"前の動き {pk['r']:.1f} ATR・2 つ目の{'安値' if v > 0 else '高値'}は 1 つ目より {abs(pk['d']):.2f} ATR {'上' if pk['d'] >= 0 else '下（ヒゲ）'}" + ('' if v > 0 else '（売りは上下逆）'), s='g')]),
                 dict(k='根拠', c=[dict(t=e['line'], s='g')])]
    it['ln']['tf'] = 'H4'
    it['id'] = f"EURUSD-DB{os.environ.get('DBTAG', '2') if os.environ.get('N50') else ''}-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['q'] = it['text'] = it['kind'] = pk['g']
    out.append(it)
json.dump(out, open(f'{ER}/results/chk_db' + os.environ.get('N50', '') + '_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
