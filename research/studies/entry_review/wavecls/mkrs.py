# 12/29 EURUSD-RS-* items (user: 「まとめた案で良さそう。1 回目と 2 回目でそれぞれダウ転換を見てほしい」「一旦その 10 件ずつは見ます」): from results/why514.json
#  (touches the old M15 entry took, the new one 0.5・今 timed out on), 10 each of: 1 底が触れる前の古い安値（線の向こう 1 ATR4 超え）, 2 出入口はもう越えていた（2 回目に来た）, 4 底の前に高値なし（V 字）.
#  Drawn: the old entry (wide_c2), the touch, 今の底 (24 h lowest) + its 出入口, 今回の底 (lowest since the touch hour) + its 出入口 (the last fixed high before it). Run from the scratchpad.
import os, json, re
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
src = open(f'{ER}/wavecls/mkbot.py').read(); exec('def waves' + src.split('def waves')[1].split('lname = ')[0])
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
C2 = {(e['v'], e['t0']): e for e in json.load(open(f'{ER}/results/wide_c2/wide.json'))}
W = json.load(open(f'{ER}/results/why514.json'))
G = [('1 底が触れる前の古い安値', '底が線から 1 ATR4 超え向こう（触れる前の古い安値）', '今の決まりは 24 時間で一番安い安値を底にする。その安値が触れる前に線を 1 ATR4 超えて向こうにあるので「底が線の所にない」として入らない'),
     ('2 線に 2 回目に来た', '出入口はもう前に終値で抜けていた', '今の決まりの底（24 時間で一番安い安値）の出入口は、1 回目でもう越えている。なので 2 回目のダウ転換を見ていない'),
     ('4 V 字（底の前に高値なし）', '底の前に確定した高値がない', '24 時間ずっと一方向に来たので、0.5 ATR4 の幅では底の前に高値ができず、出入口がない')]
def lowpick(v, a, b):
    X = Ml if v > 0 else Mh; s = X[a:b]; j = a + int(s.argmin() if v > 0 else s.argmax()); return j, float(X[j])
out = []; n = 0
for g, why, expl in G:
    ks = sorted([o for o in W if o['why'] == why], key=lambda o: o['t0']); P = [ks[round(i * (len(ks) - 1) / 9)] for i in range(10)]
    for o in P:
        n += 1; v, t0 = o['v'], o['t0']; e = C2[(v, t0)]; side = '買い' if v > 0 else '売り'; a4 = o['a4']
        i = int(MJ.searchsorted(o['te'])); a = max(0, MJ.searchsorted(t0 - 24 * 60)); i0 = int(MJ.searchsorted(t0)); Z = zigzag(a, i, ZZ * a4)
        tend = int(o['te'] + 6 * 60); it = item3(n, e); it['t'] = tend; it['lns'] = glns(e.get('gx'), t0, tend); it['marks'] = []
        it['marks'].append(dict(t=int(t0) - 15, p=round(o['lv'], 5), txt='触れた', tf='M15', hl=-v))
        it['marks'].append(dict(t=int(e['te']) - 15, p=round(e['px'], 5), txt='前の入り', tf='M15', hl=v))
        rows = [dict(k='組', c=[dict(t=g, s='w'), dict(t=expl, s='n')])]
        res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
        rows.append(dict(k='前の入り', c=[dict(t=f"{dts(e['te'])} {side}（{re.sub('^M15 ', '', e['trig'])}）、損切り {e['Ra4']:.2f} ATR4 → {res}", s='g')]))
        for tag, (j, p) in (('今の底', lowpick(v, a, i)), ('今回の底', lowpick(v, max(a, i0 - 3), i))):
            H = [z for z in Z if z[0] == v and z[1] < j]
            tg = tag if v > 0 else tag.replace('底', '山')
            it['marks'].append(dict(t=int(MJ[j]) - 15, p=round(p, 5), txt=tg, tf='M15', hl=-v))
            if H:
                it['lns'].append(dict(n=len(it['lns']) + 1, k='hz', lab=f'M15 出入口（{tg}）', tf='M15', ta=int(MJ[H[-1][1]]) - 15, pa=H[-1][2], tb=tend, pb=H[-1][2], t0=int(MJ[H[-1][1]]) - 15, t1=tend, br=0))
                d = f"{dts(MJ[j])}、線から {v * (p - o['lv']) / a4:+.2f} ATR4。出入口 {dts(MJ[H[-1][1]])}（底から {v * (H[-1][2] - p) / a4:.2f} ATR4）"
            else: d = f"{dts(MJ[j])}、線から {v * (p - o['lv']) / a4:+.2f} ATR4。前に{'高値' if v > 0 else '安値'}なし（出入口なし）"
            rows.append(dict(k=tg, c=[dict(t=d, s='g'), dict(t=('24 時間で一番' if tag == '今の底' else '触れた時からの一番') + ('安い安値' if v > 0 else '高い高値'), s='n')]))
        rows.append(dict(k='根拠', c=[dict(t=e['line'], s='g')]))
        it['id'] = f"EURUSD-RS{g[0]}-{pd.Timestamp(int(t0) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(t0)
        it['pts'] = rows; it['marks'] += waves(int(t0), v); it['ln']['tf'] = 'M15'; it['q'] = it['text'] = it['kind'] = g
        out.append(it)
json.dump(out, open(f'{ER}/results/chk_rs_20261229.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
