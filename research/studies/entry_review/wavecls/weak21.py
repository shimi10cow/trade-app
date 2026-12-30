# 12/30 あなた「H4 3波 × 日足 1波は単なる逆張りだから理由はわかる。詳細にほかの条件でわけて」→ 2 段目の後（full21 keep2a）の弱い所を、ほかの条件で分ける（読むだけ）→ results/full21/weak21.md
import json
ER = '/home/user/trade-app/research/studies/entry_review'; R = f'{ER}/results/full21'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}; PB = json.load(open(f'{R}/h1pbx3.json')); RC = json.load(open(f'{R}/rec.json')); HS = json.load(open(f'{R}/h1state.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K]
for e in E:
    k = f"{e['t0']},{e['te']},{e['v']}"; e['pbn'] = PB[k]['pba2'] if k in PB else (e['ma'].get('pba') or 0); e['rc'] = RC[k]; e['hs'] = HS.get(f"{e['te']},{e['v']}") or {}
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
wv = lambda e, tf: (lambda n: '数えなし' if not n else f'{n}波' if n < 5 else '5波以上')(own(e, tf))
def lt(e):
    ks = e['hk'].split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    if len(tl) == len(ks): return 'TL だけ（H1）' if {k.split()[-1] for k in tl} == {'H1'} else 'TL だけ（H4・日足）'
    return '水平線だけ' if not tl else '水平線と TL'
ma = lambda e: 'クロス前' if not e['ma'].get('x') else ('クロス済み・75 が向き' if e['ma'].get('ok') else 'クロス済み・75 が逆か平ら')
pb = lambda e: '—（クロス前）' if not e['ma'].get('x') else ('押し 1 回目' if e['pbn'] <= 1 else '押し 2 回目' if e['pbn'] == 2 else '押し 3 回目以上')
imp = lambda e: (lambda x: '2 未満' if x < 2 else '2〜2.5' if x < 2.5 else '2.5 以上')(e['rc']['h1imp'])
gap = lambda e: (lambda g: '—' if g is None else '狭い（1 未満）' if g < 1 else '中（1〜2）' if g < 2 else '広い（2 以上）')(e['hs'].get('gap'))
nh = lambda e: '高値更新だけ' if e['rc']['newhi'] else 'それ以外'
DIM = [('日足の波', lambda e: wv(e, 'D1')), ('4H の波', lambda e: wv(e, 'H4')), ('1時間の波', lambda e: wv(e, 'H1')), ('H1 の 20・75', ma), ('押しの回数（案 D）', pb),
       ('線の種類', lt), ('20 と 75 の開き（ATR）', gap), ('直前の H1 の逆行 h1imp', imp), ('入りの形', nh)]
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
G = [('H1 4波 × 押し 2 回目', lambda e: wv(e, 'H1') == '4波' and pb(e) == '押し 2 回目'),
     ('H4 5波以上 × 押し 2 回目', lambda e: wv(e, 'H4') == '5波以上' and pb(e) == '押し 2 回目'),
     ('H4 3波 × 押し 3 回目以上', lambda e: wv(e, 'H4') == '3波' and pb(e) == '押し 3 回目以上'),
     ('H1 3波（全体）', lambda e: wv(e, 'H1') == '3波'),
     ('日足 5波以上 × H1 の TL だけ', lambda e: wv(e, 'D1') == '5波以上' and lt(e) == 'TL だけ（H1）')]
out = ['# 弱い所をほかの条件で分ける（2 段目の後 full21 keep2a 1415 件、押しは案 D）', '', f'全体：{cell(E)}', '',
       '日足 1波（＝日足の逆張り、あなた「理由はわかる」）を除いた数も、各表の右に出した。', '']
for name, f in G:
    S = [e for e in E if f(e)]; S2 = [e for e in S if wv(e, 'D1') != '1波']
    out += [f'## {name}：{cell(S)}（日足 1波を除くと {cell(S2)}）', '']
    for dn, d in DIM:
        ks = sorted({d(e) for e in S}); 
        if len(ks) < 2: continue
        out += [f'| {dn} | 2R | 日足 1波を除く |', '|---|---|---|'] + [f"| {k} | {cell([e for e in S if d(e) == k])} | {cell([e for e in S2 if d(e) == k])} |" for k in ks] + ['']
open(f'{R}/weak21.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
