# 12/27 WF2 = WF1 rebuilt on the new lines (CONFDRAW, CONFTF, base results/{WB}/): only the cells still open (緩い方 × B〜E, H1・H4) and lines
# not answered in WF1 (user: 「見てほしいやつだけ」).
# 12/27 WF1 items (user: 「古い線が生きている入り、どういうこと？文言だけでは分からん。チャートを表示して、それ見たら分かるかな。やってみて」).
# Stage 3 of the line-situation design (tlfam.py → results/tl_family.json): a few trades from each cell 立場 × 段階 (H1・H4, D1 a few),
# with every line that matters drawn: the line that was touched, the newer steeper line (and where it broke), the older lines still alive,
# where the counter move started, and the D1 / H4 / H1 wave counts. Hold-out years left out; one item per line. Answers QA.tf. Run from the scratchpad.
import os, json, sys
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves')
import vnow, pagetime, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; WB = os.environ.get('WB', 'wide_lv')   # 12/27: the base population folder
C = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/{WB}/wide.json'))}
X = json.load(open(f'{ER}/results/tl_family.json'))
DWF = {tf: json.load(open(f'review/data/dow_EURUSD_{tf}.json')) for tf in ('M15', 'H1', 'H4', 'D1')}
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
HO = (2008, 2015, 2020)
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
TFN = {'D1': '日足', 'H4': '4H', 'H1': '1時間'}; LO = {'D1': 'H4', 'H4': 'H1', 'H1': 'M15'}
NPER = {'1本だけ': 2}
DONE = set()
for fn_ in ('chk_wt1.json', 'chk_wf1.json'):
    Lk = {x['id']: x for x in json.load(open(f'{ER}/results/{fn_}'))}
    for l_ in open(f'{ER}/db/' + os.environ.get('DBSNAP', 'whynot_20261227b.jsonl') + ''):
        y = json.loads(l_)
        if y['id'] in Lk and ((y['data'].get('ans') or '') + (y['data'].get('note') or '')).strip():
            ln = Lk[y['id']]['lns'][0]; DONE.add((Lk[y['id']]['ln']['tf'], ln['ta'], round(ln['pa'], 5)))
first = {}
for x in sorted(X, key=lambda x: x['te']):
    if yr(x['ta']) in HO or yr(x['te']) in HO: continue
    if x['tf'] == 'D1' or not x['pos'].startswith('緩い方') or x['stage'].startswith('A') or (x['tf'], x['ta'], round(x['pa'], 5)) in DONE: continue
    first.setdefault((x['tf'], x['ta'], x['pa'], x['tb'], x['pb']), x)
cells = {}
for x in first.values(): cells.setdefault((x['tf'], x['pos'], x['stage']), []).append(x)
pick = []
for (tf, pos, sg), Y in sorted(cells.items()):
    n = NPER.get(pos, 3) if tf != 'D1' else 1
    Y = sorted(Y, key=lambda x: x['te']); step = max(1, len(Y) // n)
    pick += Y[::step][:n]
pick = sorted(pick, key=lambda x: ({'D1': 0, 'H4': 1, 'H1': 2}[x['tf']], x['pos'], x['stage'], x['te']))
def st_(M, v):
    run = [m for m in M if m['vw'] == v and '途中' in m['txt']]; nar = [m for m in M if m['vw'] == v and 'なら' in m['txt']]
    if not run: return 'なし'
    n = int(''.join(c for c in run[-1]['txt'] if c.isdigit()))
    return f'{n+1}波の中' if nar and nar[-1]['t'] >= run[-1]['t'] else f'{n}波の中'
def pivp(tf, t):
    for tf_ in (tf, LO[tf]):
        for p in DWF[tf_]['piv']:
            if p[2] == t: return float(p[3])
    return None
look = []
for i, w in enumerate(pick, 1):
    e = C[(w['te'], w['v'])]; v, t0, te = e['v'], e['t0'], e['te']; x = item3(i, e); tf = w['tf']
    gr = [r for r in x['pts'] if r['k'] == '3 エリア'][0]['c'][0]['t'].replace('（触れた線）', '')
    base = dict(x['lns'][0]) if x['lns'] else dict(tf=tf)
    r = [s for s in PT[tf] if s[6] == v and s[2] == w['ta'] and abs(s[3] - w['pa']) < 1e-6 and s[4] == w['tb']][0]
    mk = lambda a, b, lab: {**base, 'ta': int(a[0]), 'pa': float(a[1]), 'tb': int(b[0]), 'pb': float(b[1]), 'lab': lab, 'tf': tf}
    lns = [mk((w['ta'], w['pa']), (w['tb'], w['pb']), f"触れた線（{TFN[tf]}）")]
    if w['steep']: lns.append(mk(w['steep'][:2], w['steep'][2:], f"急な線（{TFN[tf]}）"))
    old = [s for s in PT[tf] if s is not r and s[6] == v and s[0] < r[0] and s[1] > t0 and not (s[7] and s[7] <= t0)]
    for s in old[-3:]: lns.append(mk((s[2], s[3]), (s[4], s[5]), f"古い線・まだ生きている（{TFN[tf]}）"))
    x['lns'] = lns
    x['marks'] = [m for m in x['marks'] if 'ここで入る' in m.get('txt', '')]
    if w['sbrk']: x['marks'].append(dict(t=int(w['sbrk'] - {'H1': 60, 'H4': 240, 'D1': 1440}[tf]), p=float(lv_at([s for s in PT[tf] if s[2] == w['steep'][0] and s[4] == w['steep'][2]][0], w['sbrk'])), txt='急な線が割れた', vw=v, tf=tf))
    if w['org']:
        p_ = pivp(tf, w['org'])
        if p_ is not None: x['marks'].append(dict(t=int(w['org']), p=p_, txt='ここから逆の動き', vw=-v))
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
    pos = {'1本だけ': '同じ向きの線はこれ 1 本だけ', '一番新しい': f'一番新しい線。古い線も {len(old)} 本まだ生きている',
           '緩い方・急な線は割れた': '緩い（古い）線。後から引いた急な線は、もう割れた', '緩い方・急な線は生きている': '緩い（古い）線。後から引いた急な線は、まだ割れていない'}[w['pos']]
    rows = [dict(k='立場', c=[dict(t=pos, s='g')]),
            dict(k='逆の動き', c=[dict(t=w['stage'] + (f"（{w['n']} 波）" if w['n'] else ''), s='g')]),
            dict(k='この線', c=[dict(t=f"飛ばした点 {w['skip']}・古さ {w['age']} 倍・2 点目の後に線から {w['run']} ATR 離れた", s='g')]),
            dict(k='波', c=[dict(t=f"日足 {st_(S_['D1'], v)}・4H {st_(S_['H4'], v)}・1時間 {st_(S_['H1'], v)}", s='g')]),
            dict(k='ダウ', c=[dict(t=f"日足 {nm(d1, v)}・4H {nm(h4, v)}・1時間 {nm(h1, v)}", s='g')]),
            dict(k='根拠', c=[dict(t=gr, s='g')]),
            dict(k='入り', c=[dict(t=f"{e['trig']}・押しの底から {far:.1f} ATR", s='g')])]
    x['pts'] = rows; x['q'] = x['text'] = f"{TFN[tf]} {w['pos']}・{w['stage'][0]}"
    x['id'] = f"EURUSD-WF2-{tf}-{d(te).replace(' ', '-').replace(':', '')}"; x['kind'] = f"{TFN[tf]} {w['pos']}・{w['stage'][0]}"
    x['ln']['tf'] = tf; x['ln']['span'] = max(3, (te - min(l['ta'] for l in lns)) / 1440 + {'D1': 20, 'H4': 4, 'H1': 1}[tf])
    look.append(x)
print({tf: sum(w['tf'] == tf for w in pick) for tf in ('D1', 'H4', 'H1')}, len(look))
json.dump(look, open(f'{ER}/results/chk_wf2.json', 'w'), ensure_ascii=False)
