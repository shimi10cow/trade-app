# 12/29 EURUSD-H43* items (user: 「H4 3波がなんで弱いか、どれぐらい遅れてんのかチャートで見たい」「まんべんなく、100 件ぐらいバーっと出して、流し見でいる・いらんを決めたい」):
#  full20, 1 段目の後（keep1）, 入り足ごとに 1 件, H4 が自分の向きの 3波. 5 組 × 20 件 (A 押し 1回目まで, B 2回目・TL あり, C 2回目・水平線だけ, D 3回目, E 4回目以上),
#  each 組: half 2R reached / half not where possible, spread over the years. Run from the scratchpad.
import os, json, re
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 LINESW=1 BOTRESET=1 NOBLOCK=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys, collections
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'
src = open(f'{ER}/wavecls/mkbot.py').read(); exec('def waves' + src.split('def waves')[1].split('lname = ')[0])
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d %H:%M')
A = json.load(open(f'{ER}/results/full20/all.json')); K = {tuple(x) for x in json.load(open(f'{ER}/results/full20/keep1.json'))}
LN = collections.defaultdict(list)
for e in A:
    for z in e['hk'].split('・'):
        if z not in LN[(e['te'], e['v'])]: LN[(e['te'], e['v'])].append(z)
wvn = lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= 6 else ('7波以上' if s['n'] % 2 else '8波以上')
w = lambda e, tf: wvn(e['lab'].get(tf, {}).get('own'))
pbn = lambda e: 0 if not e['ma'].get('x') else (e['ma'].get('pba') or 0)
E = [e for e in A if e['dup'] == 1 and (e['t0'], e['te'], e['v']) in K and w(e, 'H4') == '3波']
tl = lambda e: any('TL' in z for z in LN[(e['te'], e['v'])])
G = [('A 押し 1回目まで', [e for e in E if pbn(e) <= 1]), ('B 押し 2回目・TL あり', [e for e in E if pbn(e) == 2 and tl(e)]),
     ('C 押し 2回目・水平線だけ', [e for e in E if pbn(e) == 2 and not tl(e)]), ('D 押し 3回目', [e for e in E if pbn(e) == 3]), ('E 押し 4回目以上', [e for e in E if pbn(e) >= 4])]
def pick(L, n):
    L = sorted(L, key=lambda e: e['te']); return L if len(L) <= n else [L[round(i * (len(L) - 1) / (n - 1))] for i in range(n)]
def glns(gx, t0, tend):
    L = []
    for g in gx or []:
        tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'
        if 'p1' in g: L.append(dict(n=len(L) + 1, k='old', lab=g['k'], tf=tf, ta=g['t1'], pa=g['p1'], tb=g['t2'], pb=g['p2'], t0=g['t1'], t1=int(tend), br=0))
        else: ts = int(g.get('ev') or t0 - 2 * 1440); L.append(dict(n=len(L) + 1, k='hz', lab=f"{g['k']} {g['p']:.5f}", tf='H4', ta=ts, pa=g['p'], tb=int(tend), pb=g['p'], t0=ts, t1=int(tend), br=0))
    return L
out = []; n = 0
for g, L in G:
    win = [e for e in L if e['mfe'] >= 2]; lose = [e for e in L if e['mfe'] < 2]; nw = min(len(win), 10); P = pick(win, nw) + pick(lose, min(len(lose), 20 - nw))
    if len(P) < 20: P += pick([e for e in win if e not in P], 20 - len(P))
    P.sort(key=lambda e: e['te']); print(g, len(L), '→', len(P), '2R', sum(e['mfe'] >= 2 for e in P))
    for e in P:
        n += 1; v, t0 = e['v'], e['t0']; side = '買い' if v > 0 else '売り'; bt = '底' if v > 0 else '山'
        tend = int(e['te'] + 6 * 60); it = item3(n, e); it['t'] = tend; it['lns'] = glns(e.get('gx'), t0, tend)
        nk = e['nk']; nmk = 'ネック' if nk['k'] == 'db' else '出入口'; res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
        it['marks'] = [dict(t=int(t0) - 15, p=round(e['lv'], 5), txt='触れた', tf='M15', hl=-v), dict(t=int(e['te']) - 15, p=round(e['px'], 5), txt='入る', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt=bt, tf='M15', hl=-v)]
        if nk.get('t1'): it['marks'].append(dict(t=nk['t1'] - 15, p=round(nk['p1'], 5), txt=f'1 つ目の{bt}', tf='M15', hl=-v))
        it['lns'] += [dict(n=len(it['lns']) + 1, k='hz', lab=nmk, tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=tend, pb=nk['pn'], t0=nk['tn'] - 15, t1=tend, br=0),
                      dict(n=len(it['lns']) + 2, k='hz', lab='損切り', tf='M15', ta=int(e['te']) - 15, pa=e['sl'], tb=tend, pb=e['sl'], t0=int(e['te']) - 15, t1=tend, br=0)]
        ma = 'クロス前' if not e['ma'].get('x') else ('クロス済み・75 が向きに傾く' if e['ma'].get('ok') else 'クロス済み・75 は逆か平ら')
        rows = [dict(k='組', c=[dict(t=g, s='w')]),
                dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{re.sub('^M15 ', '', e['trig'])}）、{nmk}で入る、損切り {e['Ra4']:.2f} ATR4 → {res}", s='g')]),
                dict(k='波', c=[dict(t=f"W1 {w(e, 'W1')}・D1 {w(e, 'D1')}・H4 {w(e, 'H4')}・H1 {w(e, 'H1')}", s='g')]),
                dict(k='H1 の MA', c=[dict(t=f"20・75 {ma}、クロス後の押し {pbn(e)} 回目" if e['ma'].get('x') else '20・75 クロス前', s='g')]),
                dict(k='根拠', c=[dict(t='・'.join(LN[(e['te'], e['v'])]), s='g')])]
        it['id'] = f"EURUSD-H43{g[0]}-{pd.Timestamp(int(t0) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(t0)
        it['pts'] = rows; it['marks'] += waves(int(t0), v); it['ln']['tf'] = 'M15'; it['q'] = it['text'] = it['kind'] = g
        out.append(it)
json.dump(out, open(f'{ER}/results/chk_h43_20261229.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
