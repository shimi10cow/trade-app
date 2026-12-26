# 12/26: same-bar pivot pairs (the fix) inside answered items, and whether your answers put a point on that bar
import os, sys, io, contextlib, json, pandas as pd
TF=sys.argv[1]; os.environ['TF']=TF; os.environ.setdefault('PK','1.9'); os.environ.setdefault('PIVFIX','1'); sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): import dwave as W
import pagetime
sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): import score4 as S
A=W.A; d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d %H:%M'); atr=W.atr; di=W.di
pairs=[(A[i-1],A[i]) for i in range(1,len(A)) if A[i][2]==A[i-1][2]]
print(TF,'pairs',len(pairs))
for cid,it in S.L.items():
    if f'-{TF}-' not in cid or cid in S.SUPER: continue
    mine=[x for x in S.objs if x.get('chk')==cid and x.get('src')=='dw' and not x.get('no')]
    if not mine and not S.notes.get(cid): continue
    a=int((pd.Timestamp(it['when'])-pd.Timestamp(0))//pd.Timedelta('1min')); b=it['t']
    for p,q in pairs:
        t=pagetime.page_t(p[2])
        if a<=t<=b:
            near=[x for x in mine if abs(x['t1']-t)<=0]
            # the points just before: the previous same-kind pivots
            i=A.index(q); prev=A[i-3:i-1]
            rng=(W.d1.h.iloc[di(p[2])]-W.d1.l.iloc[di(p[2])])/atr[di(p[2])] if hasattr(W,'d1') else 0
            ex=[abs(x[3]-y[3])/atr[di(p[2])] for x,y in zip(prev,(p,q)) ]
            print(cid[11:], d(t), '答えの点:', [('買' if x.get('vw',1)>0 else '売')+str(x['note']) for x in near] or 'なし', '| 1つ前の同じ側の点との差(ATR):', [round(e,2) for e in ex], '| 答えにその前の点:', [ ('買' if x.get('vw',1)>0 else '売')+str(x['note']) for x in mine if any(abs(x['t1']-pagetime.page_t(y[2]))<=0 for y in prev)] )
