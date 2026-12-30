# 12/30 review9e: あなた「いきなりダブルだけ切るの、減らしすぎじゃない？もっと断然悪いやつあるでしょ。1時間の波の数えとか。件数少なくてもいいから、これいらんよねっていうやつを切っていくべきじゃない？」
#  → results/gj21/review9e.md（読むだけ）。USDCAD を外した 8 通貨の◎の中で、1 つの条件と 2 つの条件の組み合わせを全部見て、断然悪い所を探す。
#  「断然悪い」（この時に仮で決めた）：15 件以上・2R が 20% 以下・前半（〜2014）と後半（2015〜）のどちらも 25% 以下・3 通貨以上にまたがる。
import json, math, itertools, collections
ER = '/home/user/trade-app/research/studies/entry_review'
_s = open(f'{ER}/wavecls/review9c.py').read().split("tr = lambda g")[0]; exec(_s)
P8 = [(nm, E) for nm, E in P3 if nm != 'USDCAD']
AM = [dict(e, _sym=nm) for nm, E in P8 for e in E if MARU(e)]
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
d75b = lambda e: bins(e['hs'].get('d75'), (0.5, 1, 2), ('75 から 0.5 未満', '75 から 0.5〜1', '75 から 1〜2', '75 から 2 以上'))
FEAT = {'日足の波': lambda e: wv(e, 'D1'), 'H4 の波': lambda e: wv(e, 'H4'), 'H1 の波': lambda e: wv(e, 'H1'),
        'H1 の段階': lambda e: ph(e, 'H1'), 'H4 の段階': lambda e: ph(e, 'H4'),
        'H1 逆向きの波': lambda e: opn(e, 'H1'), 'H4 逆向きの波': lambda e: opn2(e, 'H4'),
        '押し': pb, 'きっかけ': lambda e: e.get('trig') or '—', '段階': lambda e: e.get('stage') or '—',
        '線の種類': lt, '一番近い線': lambda e: str(e.get('gnear')), 'MA との位置': mapos, '20 と 75 の開き': gap, '75 からの離れ': d75b,
        '線からの離れ': ldb, '4H・1時間のダウ': lambda e: f"4H {dw(e['h4'])}・1時間 {dw(e['h1'])}", '日足 横ばい': lambda e: '横ばい' if e.get('d1flat') else '横ばいでない',
        'H1 高値更新だけ': lambda e: '更新だけ' if e['rc']['newhi'] else '更新なし'}
for e in AM: e['_f'] = {k: f(e) for k, f in FEAT.items()}
half = lambda e: e['yr'] <= 2014
base = r2(AM)
def grade(g):
    if len(g) < 15: return None
    a = [e for e in g if half(e)]; b = [e for e in g if not half(e)]; syms = collections.Counter(e['_sym'] for e in g)
    return dict(n=len(g), p=r2(g), pa=r2(a) if a else None, na=len(a), pb_=r2(b) if b else None, nb=len(b), ns=len(syms), dr=-tr(g))
res = []
keys = list(FEAT)
for k in keys:
    for v in sorted({e['_f'][k] for e in AM}):
        g = [e for e in AM if e['_f'][k] == v]; s = grade(g)
        if s: res.append((f'{k}：{v}', s, 1))
for k1, k2 in itertools.combinations(keys, 2):
    vs = collections.defaultdict(list)
    for e in AM: vs[(e['_f'][k1], e['_f'][k2])].append(e)
    for (v1, v2), g in vs.items():
        s = grade(g)
        if s: res.append((f'{k1}：{v1} × {k2}：{v2}', s, 2))
ok = lambda s: s['p'] <= 0.20 and s['pa'] is not None and s['pb_'] is not None and s['pa'] <= 0.25 and s['pb_'] <= 0.25 and s['ns'] >= 3
n1 = sum(1 for _, _, d in res if d == 1); n2 = sum(1 for _, _, d in res if d == 2)
o = ['# ◎の中で断然悪い所を探す（USDCAD を外した 8 通貨、2 段目の後 keep2a）', '',
     f"◎（8 通貨）：{len(AM)} 件・2R {100*base:.0f}%・目安の合計 {tr(AM):+d}R。", '',
     f'「断然悪い」（仮）：15 件以上・2R が 20% 以下・前半（〜2014）と後半（2015〜）のどちらも 25% 以下・3 通貨以上にまたがる。見た組み合わせ：1 つの条件 {n1} 個、2 つの条件 {n2} 個。', '',
     f'たまたまの目安：2R の率が本当は {100*base:.0f}% でも、15 件なら 20% 以下になるのは数 % くらいある。2 つの条件の組み合わせは数が多いので、たまたま悪く見えるものも混ざる。前半・後半の両方で悪い、を入れているのはそのため。', '',
     '| 条件 | 件数 | 2R | 前半 | 後半 | 通貨の数 | 切ると増える R |', '|---|---|---|---|---|---|---|']
hit = [(nm, s, d) for nm, s, d in res if ok(s)]
hit.sort(key=lambda x: (x[1]['p'], -x[1]['n']))
for nm, s, d in hit:
    o.append(f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {100*s['pa']:.0f}%（{s['na']}） | {100*s['pb_']:.0f}%（{s['nb']}） | {s['ns']} | {s['dr']:+d}R |")
# 重ねて切る（重なりを除いて）
o += ['', '## 上のものを全部切った時', '']
cut = set()
for nm, s, d in hit:
    for e in AM:
        f = e['_f']; parts = [p.split('：', 1) for p in nm.split(' × ')]
        if all(f[k] == v for k, v in parts): cut.add(id(e))
keep = [e for e in AM if id(e) not in cut]; out = [e for e in AM if id(e) in cut]
if out:
    o += [f"外れる：{len(out)} 件（2R {100*r2(out):.0f}%）。残り：{len(keep)} 件・2R {100*r2(keep):.0f}%・3R {100*rr(keep,3):.0f}%・合計 {tr(keep):+d}R（{tr(keep)-tr(AM):+d}R）・1 件あたり {tr(keep)/len(keep):+.2f}R（前 {tr(AM)/len(AM):+.2f}R）。1 通貨 1 年あたり {len(keep)/8/20:.1f} 回。", '']
    o += ['| 通貨 | ◎ | 切った後 |', '|---|---|---|']
    for nm, _ in P8:
        a = [e for e in AM if e['_sym'] == nm]; b = [e for e in keep if e['_sym'] == nm]
        o.append(f"| {nm} | {100*r2(a):.0f}%（{len(a)}） | {100*r2(b):.0f}%（{len(b)}） |")
o += ['', '## 参考：少しゆるめた候補（15 件以上・2R 25% 以下・前半後半どちらも 30% 以下・3 通貨以上、上に出たものを除く）', '', '| 条件 | 件数 | 2R | 前半 | 後半 | 通貨の数 | 切ると増える R |', '|---|---|---|---|---|---|---|']
ok2 = lambda s: s['p'] <= 0.25 and s['pa'] is not None and s['pb_'] is not None and s['pa'] <= 0.30 and s['pb_'] <= 0.30 and s['ns'] >= 3 and not ok(s)
for nm, s, d in sorted([x for x in res if ok2(x[1])], key=lambda x: (x[1]['p'], -x[1]['n']))[:30]:
    o.append(f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {100*s['pa']:.0f}%（{s['na']}） | {100*s['pb_']:.0f}%（{s['nb']}） | {s['ns']} | {s['dr']:+d}R |")
open(f'{ER}/results/gj21/review9e.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
