# 12/28 EURUSD-MF-* items from mf_pick.json (wavecls/mfpick.py): M15 の形だけ見る. Opens on M15. Marks the M15 swings the trigger saw
#  (前の高値 → ネック → 底, and the low before), your ▲ where it was placed, and the wave numbers of 日足・4H・1時間. Run from the scratchpad (mkfull.py).
import os, json, re
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime
ER = '/home/user/trade-app/research/studies/entry_review'
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
E = {(e['te'], e['v']): e for e in json.load(open(f'{ER}/results/wide_std/wide.json'))}
nn = lambda s: 'なし' if not s else f"{s['n']} 波の中"
strip_ = lambda s: re.sub(r'（[^）]*）', '', s).strip()
out = []
for i, pk in enumerate(json.load(open(f'{ER}/results/mf_pick.json')), 1):
    e = E[(pk['te'], pk['v'])]; it = item3(i, e); v = e['v']; side = '買い' if v > 0 else '売り'; L_ = pk['lab'] or {}; mf_ = pk['mf']
    hi, lo = ('高値', '安値') if v > 0 else ('安値', '高値')
    it['marks'] = [m for m in it['marks'] if 'ここで入る' in m.get('txt', '')]
    for t, p, tx, hl in ((mf_['tA'], mf_['hA'], f'前の{hi}', v), (mf_['tn'], mf_['neck'], 'ネック', v), (mf_['tb'], mf_['bot'], '底', -v), (mf_['tlA'], mf_['lA'], f'前の{lo}', -v)):
        if t is not None: it['marks'].append(dict(t=int(t) - 15, p=round(float(p), 5), txt=tx, tf='M15', hl=hl))
    if pk.get('you'): it['marks'].append(dict(t=int(pk['you']['t']), p=round(pk['you']['p'], 5), txt='あなたの ▲', tf='M15', hl=-v))
    for wtf, ms in pk['M'].items():
        for m in ms:
            vv = m['vw']; nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
            it['marks'].append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf=wtf, w=1, hl=hl))
    res = '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
    dA = '前の' + hi + 'なし' if mf_['dA'] is None else f"前の{hi}はネックより {abs(mf_['dA']):.2f} ATR4 {'外' if mf_['dA'] > 0 else '内'}側"
    it['pts'] = [dict(k='組', c=[dict(t=pk['g'], s='w')]),
                 dict(k='入り', c=[dict(t=f"{dts(e['te'])} {side}（{strip_(e['trig'])}）→ {res}", s='g')]),
                 dict(k='M15', c=[dict(t=f"{dA}／底から {mf_['far']:.1f} ATR4 で入った／12 時間の動き {mf_['impx']:.1f} ATR4", s='g')]),
                 dict(k='波', c=[dict(t=f"1時間 入る向き {nn(L_.get('H1', {}).get('own'))}・反対 {nn(L_.get('H1', {}).get('opp'))}／4H 入る向き {nn(L_.get('H4', {}).get('own'))}・反対 {nn(L_.get('H4', {}).get('opp'))}", s='g')]),
                 dict(k='根拠', c=[dict(t=e['line'], s='g')])]
    it['ln']['tf'] = 'M15'
    it['id'] = f"EURUSD-MF-{pd.Timestamp(int(e['te']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['q'] = it['text'] = it['kind'] = pk['g']
    out.append(it)
json.dump(out, open(f'{ER}/results/chk_mf_20261228.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)))
