# 12/27 WT2 = WT1 rebuilt on the new lines (CONFDRAW, CONFTF, base results/{WB}/), only lines not answered in WT1 (user: 「チェックつけてほしいところ、出し直して。見てほしいやつだけ」).
# 12/26 WT1 items (user: 「推進トレンドラインが効いてると判断したやつが、ちゃんといいラインになってるか全部チェックする。日足・4時間・1時間全部。怪しいやつ全部出して」).
# v2 (user: 「丸が全部ずれてる」「根拠を前みたいに出して」「その時間足の波のカウントを、切り替えたら表示」「質問はいらない、短く」):
#  - suspect = on the line's own TF, before the touch, a close beyond it (xc >= 1) or a whole candle beyond it (xd >= 1), the line valued as the chart draws it
#    (tlq.py fix: cand_v7's lv_at sits one bar early). Wicks alone are fine (user).
#  - one item per line (its first trade); lines starting in a hold-out year left out; marks: 実体越え bars, ここで入る, and the D1 / H4 / H1 wave counts
#    from their latest start (each shown only on its TF, buy red / sell blue). Short rows, no question. Answers QA.tl. Run from the scratchpad.
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves')
import vnow, pagetime, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; WB = os.environ.get('WB', 'wide_lv')   # 12/27: the base population folder
C = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/{WB}/wide.json'))}
X = json.load(open(f'{ER}/results/tl_quality.json'))
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
HO = (2008, 2015, 2020)
_m = bars('1h', 60); TB = {'H1': (_m[0], _m[3]), 'H4': (HJ, Hc), 'D1': (DJ, Dc)}; BL = {'H1': 60, 'H4': 240, 'D1': 1440}
DONE = set()   # lines already answered in WT1 / WF1 (same TF and 1st point)
for fn_, db_ in (('chk_wt1.json', '' + os.environ.get('DBSNAP', 'whynot_20261227b.jsonl') + ''), ('chk_wf1.json', os.environ.get('DBSNAP', 'whynot_20261227b.jsonl'))):
    Lk = {x['id']: x for x in json.load(open(f'{ER}/results/{fn_}'))}
    for l_ in open(f'{ER}/db/{db_}'):
        y = json.loads(l_)
        if y['id'] in Lk and ((y['data'].get('ans') or '') + (y['data'].get('note') or '')).strip():
            for ln in Lk[y['id']]['lns'][:1]: DONE.add((ln['tf'] if ln.get('tf') in ('H1', 'H4', 'D1') else Lk[y['id']]['ln']['tf'], ln['ta'], round(ln['pa'], 5)))
first = {}
for x in sorted(X, key=lambda x: x['te']):
    if (x['tf'], x['ta'], round(x['pa'], 5)) in DONE: continue
    if not (x['xc'] >= 1 or x['xd'] >= 1) or yr(x['ta']) in HO: continue
    first.setdefault((x['tf'], x['ta'], x['pa'], x['tb'], x['pb']), x)
pick = sorted(first.values(), key=lambda x: ({'D1': 0, 'H4': 1, 'H1': 2}[x['tf']], x['te']))
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
TFN = {'D1': '日足', 'H4': '4H', 'H1': '1時間'}
def st_(M, v):
    run = [m for m in M if m['vw'] == v and '途中' in m['txt']]; nar = [m for m in M if m['vw'] == v and 'なら' in m['txt']]
    if not run: return 'なし'
    n = int(''.join(c for c in run[-1]['txt'] if c.isdigit()))
    return f'{n+1}波の中' if nar and nar[-1]['t'] >= run[-1]['t'] else f'{n}波の中'
look = []
for i, w in enumerate(pick, 1):
    e = C[(w['te'], w['v'])]; v, t0, te = e['v'], e['t0'], e['te']; x = item3(i, e); tf = w['tf']
    gr = [r for r in x['pts'] if r['k'] == '3 エリア'][0]['c'][0]['t'].replace('（触れた線）', '')
    x['lns'] = [l for l in x['lns'] if abs(l['ta'] - w['ta']) < 5 and abs(l['pa'] - w['pa']) < 1e-6] or x['lns']
    for l in x['lns']: l['lab'] = f"{TFN[tf]} 推進TL"
    J, Cc = TB[tf]
    x['marks'] = [m for m in x['marks'] if 'ここで入る' in m.get('txt', '')]
    for b in w['brk']:
        k = J.searchsorted(b, 'right') - 1; x['marks'].append(dict(t=int(b - BL[tf]), p=float(Cc[k]), txt='実体越え', vw=v, tf=tf))
    now = te if pagetime.usdst(te) else te - 60; S_ = vnow.snapshot(now)
    for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        mv = [m for m in S_[wtf] if m['vw'] == v]
        k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
        for m in mv[k0:]:
            n = ''.join(c for c in m['txt'] if c.isdigit()); hl = -v if m['txt'] == '起点' else (v if int(n) % 2 else -v)
            lab = '起点' if m['txt'] == '起点' else n + ('?' if 'なら' in m['txt'] else '')
            x['marks'].append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt=lab, vw=v, tf=wtf, w=1, hl=hl))
    for m in x['marks']: m.setdefault('vw', v)
    h4, h1, d1 = tr('H4', t0), tr('H1', t0), tr('D1', t0)
    i0 = MJ.searchsorted(t0 - 4 * 60); ie = MJ.searchsorted(te, 'right') - 1; xx = (Ml if v > 0 else Mh)[i0:ie + 1]
    far = v * (Mc[ie] - (xx.min() if v > 0 else xx.max())) / e['a4']
    cts = sorted({tf_ for tf_ in ('H4', 'H1') for r in CT[tf_] if r[6] == v and r[0] <= te and r[2] >= t0 - BACK[tf_] and r[7] and r[7] <= te})
    rows = [dict(k='この線', c=[dict(t=f"実体越え {w['xc']} 回（深さ最大 {w['dmax']} ATR）・足ごと離れた {w['xd']} 本・ヒゲ {w['xw']} 本", s='g')]),
            dict(k='波', c=[dict(t=f"日足 {st_(S_['D1'], v)}・4H {st_(S_['H4'], v)}・1時間 {st_(S_['H1'], v)}", s='g')]),
            dict(k='ダウ', c=[dict(t=f"日足 {nm(d1, v)}・4H {nm(h4, v)}・1時間 {nm(h1, v)}", s='g')]),
            dict(k='根拠', c=[dict(t=gr, s='g')]),
            dict(k='調整TL', c=[dict(t=('割れた：' + '・'.join(cts)) if cts else 'なし', s='g')]),
            dict(k='入り', c=[dict(t=f"{e['trig'].replace('M15 ', 'M15 ')}・押しの底から {far:.1f} ATR", s='g')])]
    x['pts'] = rows; x['q'] = x['text'] = f"{TFN[tf]} 推進TL"
    x['id'] = f"EURUSD-WT2-{tf}-{d(te).replace(' ', '-').replace(':', '')}"; x['kind'] = f"{TFN[tf]} 推進TL"
    x['ln']['tf'] = tf; x['ln']['span'] = max(3, (te - w['ta']) / 1440 + {'D1': 20, 'H4': 4, 'H1': 1}[tf])
    look.append(x)
print({tf: sum(w['tf'] == tf for w in pick) for tf in ('D1', 'H4', 'H1')}, len(look))
json.dump(look, open(f'{ER}/results/chk_wt2.json', 'w'), ensure_ascii=False)
