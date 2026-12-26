# 12/26: 案F (4H Dow 1.8 ATR) answers — what the extra swings look like where you chose 案2 / 案1
import json, os, sys, io, contextlib, pandas as pd, numpy as np
os.environ.update(TF='H4', PK='1.9', PIVFIX='1'); sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): import dwave as W
import pagetime
X=W.d1.reset_index(drop=True); a7=W.atr; T=W.d1t
tr=pd.Series(np.maximum(X.h-X.l, np.maximum(abs(X.h-X.c.shift()), abs(X.l-X.c.shift()))))
a100=tr.rolling(600,min_periods=50).median().to_numpy()
N={}
for ln in open('../db/whynot_20261226n.jsonl'):
    o=json.loads(ln[ln.index('{'):]); N[o['id']]=(o.get('data') or {}).get('note','').strip()
D1=json.load(open('out/vwave_D1.json'))
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
for it in json.load(open('../results/chk_dwc1.json'))['look']:
    if '-DWCF-' not in it['id'] and '-DWCE-' not in it['id']: continue
    t0,t1=it['dif']; s=int((pd.Timestamp(it['when'])-pd.Timestamp(0))//pd.Timedelta('1min'))
    inv=lambda t: t-60 if not pagetime.usdst(t-60) else t
    i0=W.di(inv(s)); i1=W.di(inv(t1))
    g=[m for m in it['ghost']]; b=it['marks']
    # extra swings: 案2 marks not in 案1 (by time)
    bt={m['t'] for m in b}; ex=[m for m in g if m['t'] not in bt]
    rng=abs(max(m['p'] for m in g+b)-min(m['p'] for m in g+b))/a7[i1]
    hd=[m for m in D1 if m['t']<=t0 and '途中' not in m['txt']]
    dv=[m for m in hd if m['vw']==it['s']][-1:]
    print(it['id'][11:], f"{N.get(it['id'],'未')[:8]:8}", '日数', (t1-s)//1440, f"ATR比 {a7[i1]/a100[i1]:.2f}", f"幅 {rng:.1f}ATR", '今', len(b), '案', len(g), '日足の同じ目線', [(m['txt'],d(m['t'])) for m in dv], '日足の最後', (hd[-1]['txt'], '買' if hd[-1]['vw']>0 else '売', d(hd[-1]['t'])) if hd else '')
print('--- 案2 で増える押し（増えた点の前後の足）')
for it in json.load(open('../results/chk_dwc1.json'))['look']:
    if '-DWCF-' not in it['id']: continue
    g=sorted(it['ghost'],key=lambda m:m['t']); bt={m['t'] for m in it['marks']}
    out=[]
    for k in range(2,len(g)):
        if g[k-1]['t'] in bt and g[k]['t'] in bt: continue
        i=W.di(g[k]['t']-60); a=a7[i]
        imp=abs(g[k-1]['p']-g[k-2]['p']); pb=abs(g[k]['p']-g[k-1]['p'])
        if g[k]['txt'].isdigit() and int(g[k]['txt'])%2==0: out.append(f"{g[k]['txt']}:押し{pb/a:.1f}ATR/{pb/imp:.0%}")
    print(it['id'][11:], f"{N.get(it['id'],'未')[:7]:7}", ' '.join(out))
