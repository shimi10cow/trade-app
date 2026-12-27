import re,json; exec(open('ddhalf.py').read().split("C=[(")[0]); sys.path.insert(0,'ea')
from concurrent.futures import ProcessPoolExecutor
def fixed(c):      # same method as the 31 %: lots from the starting capital, no compounding; half while >= 10 % (of the capital) below the peak
    nm,a,b,ha,hb,_=c; cash=0.; pk=0.; act=[]; eq=np.empty(n); e=0.; close=[[] for _ in range(n)]
    for i in range(n):
        for w,j,f,p in T[i]:
            m=(a,b)[w]
            if not m: continue
            s=m*(.5 if (ha,hb)[w] and pk-e>=.1 else 1); close[j].append(s*p)
            if len(f): act.append((i,j,f,s))
        cash+=sum(close[i]); act=[x for x in act if x[1]>i]; e=cash+sum(x[3]*x[2][i-x[0]] for x in act); eq[i]=e; pk=max(pk,e)
    return '単利 '+nm,round(eq[-1]/yr*100),round((np.maximum.accumulate(np.maximum(eq,0))-eq).max()*100,1)
MA={k:int(v) for k,v in re.findall(r"'([^']+)': (\d+)",re.search(r'const MIN_ACC = \{(.*?)\}',open('ea/ea_live.js').read(),re.S).group(1))} if __name__=='__main__' else None
def acc(c):
    global T; cap,keys=c; T2=[[] for _ in range(n)]
    for r in U[U.key.isin(keys)].itertuples():
        i=G.searchsorted(r.t); j=min(G.searchsorted(r.et),n-1); f,p=vu(r); T2[i].append((0,j,np.nan_to_num(f(i,j))*.01 if j>i else np.zeros(0),p*.01))
    T=T2; return cap,len(keys),int(U.key.isin(keys).sum()/yr),sim((cap,1,0,1,0,.1))[1:3]
if __name__=='__main__':
    C=[('自分 半分なし',1,0,0,0,.1),('自分 半分あり',1,0,1,0,.1),('家 なし',0,1,0,0,.1),('家 あり',0,1,0,1,.1),('合算 自分だけ',1,1,1,0,.1),('合算 両方',1,1,1,1,.1),('合算 なし',1,1,0,0,.1)]
    R_=[(f'自分{r}%',r,0,1,0,.1) for r in(.5,1,1.5,2)]+[(f'合算 自分{r}%',r,1,1,0,.1) for r in(.5,1,1.5,2)]
    A_=[(k,[x for x,v in MA.items() if v<=k and x in set(U.key)]) for k in(20,30,50,100,150,300)]
    with ProcessPoolExecutor(4) as ex:
        a=ex.map(fixed,C); b=ex.map(sim,R_); c=ex.map(acc,A_)
        for r in a: print(*r)
        for r in b: print(*r[:3])
        for r in c: print(*r)
    def st(p): return dict(n=len(p),pf=round(p[p>0].sum()/-p[p<0].sum(),2),wr=round((p>0).mean()*100,1),py=round(len(p)/yr))
    h=np.where(G5,.5,1)*M.p; print('自分',st(U.R)); print('家',st(h)); print('合',st(pd.concat([U.R*.01,h])))
    for nm,p,e in(('自',U.R*.01,U.et),('家',h,M.et),('合',pd.concat([U.R*.01,h]),pd.concat([U.et,M.et]))):
        m=pd.Series(p.values,pd.DatetimeIndex(e)).resample('ME').sum(); print(nm,'負け月%',round((m<0).mean()*100))
    # per EA-symbol: R (1R = the stop) and size at 1x
    exec(open('lots.py').read().split("t=pd.DataFrame")[0].split('\n',1)[1].replace("M=pd.read_pickle('ub_new.pkl').sort_values('et');","")); M['pr']=M.pr.replace('NASDAQ100','US100')
    M['mult']=np.where(f,mult,.82); stop=np.where(M.pair=='NASDAQ100',.05,np.where(M.s=='B',40,150)*pip/M.entry); M['R']=M.p/(M.mult*stop); M['one']=M.p/M.mult*100; o={}; fam={}
    print('R範囲',M.R.min(),M.R.max())
    for (s,p),g in M.groupby(['s','pr']):
        x=g.sort_values('et').R; e=x.cumsum(); y=g.date.astype(str).str[:4].astype(int); pos,neg=g.one[g.one>0],g.one[g.one<=0]
        o[f'IE{s}@{p}']=[int(y.min()),int(y.max()),len(x),int((x>0).sum()),int((x<=0).sum()),round((x>0).mean()*100,1),round(x.mean(),3),round(x[x>0].sum()/max(-x[x<0].sum(),1e-9),2),round((e.cummax().clip(lower=0)-e).max(),1),round(len(x)/yr,1),round(x.sum()/yr,1),round(-neg.mean(),3) if len(neg) else 0,round(pos.mean(),3)]
    for s,g in M.groupby('s'): fam['IE'+s]=dict(avg=round(g.R.mean(),3),sd=round(g.R.std(),3))
    json.dump(dict(o=o,fam=fam),open('hstat.json','w')); print(json.dumps(o)); print(fam)
