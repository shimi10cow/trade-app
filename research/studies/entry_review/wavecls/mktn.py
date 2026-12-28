# 12/28 EURUSD-TN-* items (user: 「次のアンサーでいいから、もう一回チャートを作り直してくれるか？いいやつと悪いやつ、いろいろ混ぜ込んでいいから」):
#  the new M15 trigger (TRIGN=1 ダウ転換 main / ダブルボトム・トップ earlier, both at the line; REARM=1 a line is looked at again; TLOG=1) against the old one,
#  4 years 2010・2013・2017・2023 (scratchpad trign/ vs wide_c2/, same flags otherwise). Groups spread evenly over time. Opens on M15.
#  Run from the scratchpad (mkfull.py).
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
strip_ = lambda s: re.sub(r'（[^）]*）', '', s).strip()
YS = (2010, 2013, 2017, 2023)
O = [e for y in YS for e in json.load(open(f'{SP}/wide_c2/wide_{y}.json'))]
N = [e for y in YS for e in json.load(open(f'{SP}/trign/wide_{y}.json'))]
T = [x for y in YS for x in json.load(open(f'{SP}/trign/wide_{y}_diag.json'))['log'] if x.get('why') == '入らず']
ko = {(e['te'], e['v']) for e in O}; kn = {(e['te'], e['v']) for e in N}
tnm_ = lambda e: strip_(e['trig']).replace('TL抜け→', '').replace('TL未抜け→', '')
def same_line(a, b): return a['v'] == b['v'] and abs(a['lv'] - b['lv']) <= 0.3 * a['a4']
def prev(e):   # an earlier touch of the same line within 3 days: an entry (new rule) or a touch that ended with no entry
    pe = [x for x in N if x['te'] < e['t0'] and e['t0'] - x['te'] <= 3 * 1440 and same_line(e, x)]
    pt = [x for x in T if x['t0'] < e['t0'] and e['t0'] - x['t0'] <= 3 * 1440 and same_line(e, x)]
    return pe, pt
sec = [e for e in N if any(prev(e))]
G = [('新しい決まりだけで入った（前の決まりでは入らない）', [e for e in N if (e['te'], e['v']) not in ko and e not in sec], 18, 'new'),
     ('前の決まりだけで入った（新しい決まりでは入らない）', [e for e in O if (e['te'], e['v']) not in kn], 20, 'old'),
     ('両方で入った・ダウ転換', [e for e in N if (e['te'], e['v']) in ko and tnm_(e).endswith('ダウ転換') and e not in sec], 10, 'new'),
     ('両方で入った・ダブルボトム／トップ', [e for e in N if (e['te'], e['v']) in ko and not tnm_(e).endswith('ダウ転換') and e not in sec], 10, 'new'),
     ('同じ線の 2 回目の反発で入った（前の触れは入らず）', [e for e in sec if prev(e)[1] and not prev(e)[0]], 12, 'new'),
     ('同じ線で 2 回入った（2 回目）', [e for e in sec if prev(e)[0]], 10, 'new'),
     ('触れたのに入らなかった（24 時間で形ができず）', [x for x in T if x['trig'] == '時間切れ'], 10, 'touch'),
     ('触れたのに入らなかった（線を 1 ATR4 越えて失敗）', [x for x in T if x['trig'] == '失敗'], 10, 'touch')]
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
out = []; n = 0
for g, a, k, src in G:
    a = sorted(a, key=lambda e: e['t0']); P = a if len(a) <= k else [a[round(i * (len(a) - 1) / (k - 1))] for i in range(k)]
    print(g, len(a), '→', len(P), '' if src == 'touch' else f"2R {round(100 * sum(e['mfe'] >= 2 for e in a) / len(a)) if a else '-'}%")
    for e in P:
        n += 1; v = e['v']; side = '買い' if v > 0 else '売り'; lo, hi = ('安値', '高値') if v > 0 else ('高値', '安値')
        if src == 'touch':
            t0 = e['t0']; tend = t0 + 24 * 60 if e['trig'] == '時間切れ' else e['te']
            it = dict(id=f"EURUSD-TN-{pd.Timestamp(int(t0) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}-t", t=int(tend + 3 * 60), s=v, when=pd.Timestamp(int(t0) * 60, unit='s').strftime('%y-%m-%d %H:%M'), items=[],
                      ln=dict(ta=int(t0), pa=0, tb=int(t0), pb=0, t0=int(t0), t1=int(t0), br=0, pk='-', tf='M15', dow=True),
                      lns=[dict(n=1, k='hz', lab=f"{e['line']} {e['lv']:.5f}", tf='H4', ta=int(t0 - 2 * 1440), pa=e['lv'], tb=int(tend + 6 * 60), pb=e['lv'], t0=int(t0 - 2 * 1440), t1=int(tend + 6 * 60), br=0)],
                      marks=[dict(t=int(t0) - 15, p=round(e['lv'], 5), txt='ここで触れた', tf='M15', hl=-v)])
            res = '24 時間の間に M15 の形ができず（時間切れ）' if e['trig'] == '時間切れ' else f"{dts(e['te'])} 線を 1 ATR4 越えて失敗"
            it['pts'] = [dict(k='組', c=[dict(t=g, s='w')]), dict(k='触れた', c=[dict(t=f"{dts(t0)} {side}の線に触れた → {res}", s='g')]), dict(k='根拠', c=[dict(t=e['line'], s='g')])]
        else:
            it = item3(n, e); nk = e.get('nk') if src == 'new' else None
            it['marks'] = [m for m in it['marks'] if 'ここで入る' in m.get('txt', '')]
            if nk:
                it['lns'] = [l for l in it['lns'] if 'M15 ネック' not in l['lab']] + [dict(n=len(it['lns']) + 1, k='hz', lab='M15 ネック（新しい決まり）', tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=int(e['te'] + 3 * 60), pb=nk['pn'], t0=nk['tn'] - 15, t1=int(e['te'] + 3 * 60), br=0)]
                it['marks'] += [dict(t=nk['tn'] - 15, p=round(nk['pn'], 5), txt='ネック', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt='底' if v > 0 else '山', tf='M15', hl=-v)]
                if nk.get('t1'): it['marks'].append(dict(t=nk['t1'] - 15, p=round(nk['p1'], 5), txt='1 つ目の' + ('底' if v > 0 else '山'), tf='M15', hl=-v))
            if e.get('lv'): it['marks'].append(dict(t=int(e['t0']) - 15, p=round(e['lv'], 5), txt='触れた', tf='M15', hl=-v))
            if g.startswith('同じ線'):
                pe, pt = prev(e)
                for x in pe: it['marks'].append(dict(t=int(x['te']) - 15, p=round(x['px'], 5), txt='1 回目の入り', tf='M15', hl=v))
                for x in pt: it['marks'].append(dict(t=int(x['t0']) - 15, p=round(x['lv'], 5), txt='前の触れ（入らず）', tf='M15', hl=-v))
            res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
            how = ('ダブルボトム・トップのネック' if nk['k'] == 'db' else 'ダウ転換のネック（底の手前の戻り高値）' if v > 0 else 'ダウ転換のネック（山の手前の押し安値）') + ('（両方のネックが同時に割れた）' if nk['both'] else '') if nk else '前の決まりのネック（一番新しい' + hi + 'の前の' + lo + '）'
            it['pts'] = [dict(k='組', c=[dict(t=g, s='w')]), dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip_(e['trig'])}）→ {res}", s='g')]),
                         dict(k='M15', c=[dict(t=how, s='g')]), dict(k='根拠', c=[dict(t=e['line'], s='g')])]
            it['id'] = f"EURUSD-TN-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}" + ('-o' if src == 'old' else '')
        it['marks'] += waves(int(e['te'] if src != 'touch' else e['t0']), v); it['ln']['tf'] = 'M15'; it['q'] = it['text'] = it['kind'] = g
        out.append(it)
json.dump(out, open(f'{ER}/results/chk_tn_20261228.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
