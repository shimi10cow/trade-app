# 12/28 EURUSD-ZY-* items (user: 「うだうだしてるだの、動きが速いだの、直近の。気になるところを上げて。いろんなカテゴリーで 100 ぐらい。今どっちのルールでも入らないやつ、
#  1.9 の方が遅くなるパターン。水平線の根拠とかは全部新しいルールで」): from the 4-year new-trigger runs (trign/ 0.5 ATR4, trign_m/ 1.9 ATR7) and zzfeat.json.
#  Ground lines are drawn from each entry's own record (gx, the runs' rules), not recomputed. Wording: ダウ転換で割る線＝出入口, ダブルの間＝ネック. Run from the scratchpad.
import os, json, re
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
strip_ = lambda s: re.sub(r'（[^）]*）', '', s).strip()
YS = (2010, 2013, 2017, 2023)
TA = {(e['v'], e['t0']): e for y in YS for e in json.load(open(f'{SP}/trign/wide_{y}.json'))}
TB = {(e['v'], e['t0']): e for y in YS for e in json.load(open(f'{SP}/trign_m/wide_{y}.json'))}
FZ = {tuple(int(x) for x in k.split(',')): v for k, v in json.load(open(f'{SP}/zzfeat.json')).items()}
K = {k: [tuple(x) for x in v] for k, v in json.load(open(f'{SP}/zzm_keys.json')).items()}
ent = [k for k in set(TA) | set(TB)]; tch = [k for k, g_ in FZ.items() if g_.get('touch')]
dbh = lambda k: max([(x['nk']['pn'] - x['nk']['pb']) * x['v'] / x['a4'] for x in (TA.get(k), TB.get(k)) if x and x['nk'] and x['nk']['k'] == 'db'] or [0])
G = [('1.9 ATR7 の方が遅く入った', K['late'], 12),
     ('1.9 ATR7 の方が早く入った', K['early'], 8),
     ('直前の動きが速い（触れる前 12 時間で 3 ATR4 以上）', [k for k in ent if FZ[k]['imp'] >= 3], 12),
     ('うだうだして来た（触れる前 12 時間、まっすぐ度 0.1 以下）', [k for k in ent if FZ[k]['er'] <= 0.1], 12),
     ('線を越え過ぎてから入った（触れてから入るまでに 0.5 ATR4 以上）', [k for k in ent if FZ[k].get('ov', 0) >= 0.5], 12),
     ('ダブルの縦が大きい（ネックまで 1.5 ATR4 以上）', [k for k in ent if dbh(k) >= 1.5], 10),
     ('どちらでも入らない・その後 3 ATR4 以上動いた', [k for k in tch if FZ[k]['fav'] >= 3], 14),
     ('どちらでも入らない・その後動かない（1 ATR4 未満）', [k for k in tch if FZ[k]['fav'] < 1], 6),
     ('両方同じ足で入った・2R 届いた', [k for k in K['same'] if TA[k]['mfe'] >= 2], 7),
     ('両方同じ足で入った・2R 届かず', [k for k in K['same'] if TA[k]['mfe'] < 2], 7)]
def waves(te, v):
    now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = []
    for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        for vv in (v, -v):
            mv = [m for m in S[wtf] if m['vw'] == vv]
            k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
            for m in mv[k0:]:
                nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
                M.append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf=wtf, w=1, hl=hl))
    return M
def glns(gx, t0, tend):
    L = []
    for g in gx or []:
        tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'
        if 'p1' in g: L.append(dict(n=len(L) + 1, k='old', lab=g['k'], tf=tf, ta=g['t1'], pa=g['p1'], tb=g['t2'], pb=g['p2'], t0=g['t1'], t1=int(tend), br=0))
        else: ts = int(g.get('ev') or t0 - 2 * 1440); L.append(dict(n=len(L) + 1, k='hz', lab=f"{g['k']} {g['p']:.5f}", tf='H4', ta=ts, pa=g['p'], tb=int(tend), pb=g['p'], t0=ts, t1=int(tend), br=0))
    return L
lname = lambda nk: 'ネック' if nk['k'] == 'db' else '出入口'
out = []; seen = set(); n = 0
for g, ks, k in G:
    ks = sorted([x for x in ks if x not in seen], key=lambda x: x[1]); P = ks if len(ks) <= k else [ks[round(i * (len(ks) - 1) / (k - 1))] for i in range(k)]
    print(g, len(ks), '→', len(P))
    for key in P:
        seen.add(key); n += 1; v = key[0]; side = '買い' if v > 0 else '売り'; fz = FZ[key]
        if fz.get('touch'):
            t0 = key[1]; tend = t0 + 2 * 1440
            it = dict(id=f"EURUSD-ZY-{pd.Timestamp(int(t0) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}-t", t=int(t0 + 30 * 60), s=v, when=pd.Timestamp(int(t0) * 60, unit='s').strftime('%y-%m-%d %H:%M'), items=[],
                      ln=dict(ta=int(t0), pa=0, tb=int(t0), pb=0, t0=int(t0), t1=int(t0), br=0, pk='-', tf='M15', dow=True), lns=glns(fz['gx'], t0, tend),
                      marks=[dict(t=int(t0) - 15, p=round(fz['lv'], 5), txt='ここで触れた', tf='M15', hl=-v)])
            w = lambda tr: '24 時間で形ができず' if tr == '時間切れ' else '線を 1 ATR4 越えて失敗'
            rows = [dict(k='組', c=[dict(t=g, s='w')]), dict(k='触れた', c=[dict(t=f"{dts(t0)} {side}の線に触れた → 0.5：{w(fz['trig'])}／1.9：{w(fz['trigB'])}", s='g')]),
                    dict(k='その後', c=[dict(t=f"2 日で線から 入る向きに最大 {fz['fav']:.1f} ATR4・逆に最大 {fz['adv']:.1f} ATR4", s='g')]),
                    dict(k='来方', c=[dict(t=f"触れる前 12 時間：動き {fz['imp']:.1f} ATR4・まっすぐ度 {fz['er']:.2f}", s='g')]), dict(k='根拠', c=[dict(t=fz['line'], s='g')])]
            it['when'] = dts(t0)
        else:
            a, b = TA.get(key), TB.get(key); e = a or b
            it = item3(n, e); tend = int(max(x['te'] for x in (a, b) if x) + 3 * 60); it['lns'] = glns(e.get('gx'), e['t0'], tend); it['marks'] = []
            rows = [dict(k='組', c=[dict(t=g, s='w')])]
            for tag, x in (('0.5', a), ('1.9', b)):
                if not x: rows.append(dict(k=tag, c=[dict(t='同じ触れでは入らない', s='g')])); continue
                nk = x['nk']; res = '2R 届いた' if x['mfe'] >= 2 else f"2R 届かず（最大 {x['mfe']:.1f}R）"
                it['lns'].append(dict(n=len(it['lns']) + 1, k='hz', lab=f'M15 {lname(nk)}（{tag}）', tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=tend, pb=nk['pn'], t0=nk['tn'] - 15, t1=tend, br=0))
                it['marks'] += [dict(t=int(x['te']) - 15, p=round(x['px'], 5), txt=f'ここで入る（{tag}）', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt=('底' if v > 0 else '山') + f'（{tag}）', tf='M15', hl=-v)]
                if nk.get('t1'): it['marks'].append(dict(t=nk['t1'] - 15, p=round(nk['p1'], 5), txt=('1 つ目の底' if v > 0 else '1 つ目の山') + f'（{tag}）', tf='M15', hl=-v))
                rows.append(dict(k=tag, c=[dict(t=f"{dts(x['te'])} {side}（{strip_(x['trig'])}）、{lname(nk)}で入る、損切り {x['Ra4']:.2f} ATR4 → {res}", s='g')]))
            it['marks'].append(dict(t=int(e['t0']) - 15, p=round(e['lv'], 5), txt='触れた', tf='M15', hl=-v))
            rows += [dict(k='来方', c=[dict(t=f"触れる前 12 時間：動き {fz['imp']:.1f} ATR4・まっすぐ度 {fz['er']:.2f}／触れてから線を越えた幅 {fz.get('ov', 0):.1f} ATR4", s='g')]), dict(k='根拠', c=[dict(t=e['line'], s='g')])]
            it['id'] = f"EURUSD-ZY-{pd.Timestamp(int(e['t0']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"
        it['pts'] = rows; it['marks'] += waves(int(key[1]), v); it['ln']['tf'] = 'M15'; it['q'] = it['text'] = it['kind'] = g
        out.append(it)
json.dump(out, open(f'{ER}/results/chk_zy_20261228.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
