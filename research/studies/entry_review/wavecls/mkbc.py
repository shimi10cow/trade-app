# 12/27 B・C version of mkrg.py (user: 「B と C に該当するものを上げて」): EURUSD-BC-* items from bc_pick.json. Per TF 10: 6 レンジ中 + 4 抜け,
#  2R yes/no mixed, hold-out years left out. The chart shows the box (top / bottom from its start to the entry) and that TF's counts, both views.
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; sys.path.insert(0, f'{ER}/waves'); sys.path.insert(0, f'{ER}/wavecls')
import pagetime
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d %H:%M')
E = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_std/wide.json'))}
TFN = {'D1': '日足', 'H4': '4H'}; BLT = {'D1': 1440, 'H4': 240}
PK_ = json.load(open(f'{ER}/results/bc_pick.json'))   # from rgpick.py (clean env)
out = []
for i, pk in enumerate(PK_, 1):
    tf = pk['tf']; x = pk
    e = E[(x['te'], x['v'])]; it = item3(i, e); te = e['te']; now = te if pagetime.usdst(te) else te - 60
    gg = pk['g']; side = '買い' if e['v'] > 0 else '売り'
    pt = lambda t: int(t if pagetime.usdst(t) else t + 60)
    it['lns'] = [l for l in it['lns'] if l['k'] != 'hz' or 'M15' in l.get('lab', '')]
    for snm, pv in (('上', gg['hi']), ('下', gg['lo'])):
        it['lns'].append(dict(n=len(it['lns']) + 1, k='hz', lab=f'{TFN[tf]}の最近 60 本の{snm}', tf=tf, ta=pt(gg['t0']), pa=float(pv), tb=int(te), pb=float(pv), t0=pt(gg['t0']), t1=int(te), br=0))
    it['marks'] = [m for m in it['marks'] if 'ここで入る' in m.get('txt', '')]
    for vv in (1, -1):
        for m in [m for m in pk['M'] if m['vw'] == vv]:
            nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
            it['marks'].append(dict(t=pt(m['t']), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf=tf, w=1, hl=hl))
    stt = f"入れ替わり {gg['B']} 回・進んだ割合 {gg['C']:.2f}（最近 60 本）"
    it['pts'] = [dict(k='判定', c=[dict(t=f"{TFN[tf]}：{stt}", s='w')]),
                 dict(k='箱', c=[dict(t=f"上 {gg['hi']:.5f}・下 {gg['lo']:.5f}（{dts(gg['t0'])} から）", s='g')]),
                 dict(k='入り', c=[dict(t=f"{dts(te)} {side} → {'2R 届いた' if e['mfe'] >= 2 else '2R 届かず'}（{e['line']}）", s='g')])]
    it['ln']['tf'] = tf; it['id'] = f"EURUSD-BC{tf}-{pd.Timestamp(int(te) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"
    it['q'] = it['text'] = it['kind'] = f'{TFN[tf]}のレンジ（B・C）'; out.append(it)
json.dump(out, open(f'{ER}/results/chk_bc_20261227.json', 'w'), ensure_ascii=False); print('出す', len(out))
