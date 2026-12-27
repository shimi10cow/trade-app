import json,re,pandas as pd,datetime as dt
G=json.load(open('g29/raw.json'))
def dd(r): y=r['seg'][:4]; m=re.search(r'年(\d+)月(\d+)',r['date']); return f'{y}-{int(m[1]):02d}-{int(m[2]):02d}'
bad=0
for f,y,src in(('w25/trades.csv','2025','bak/trades_v3.csv'),('work/trades.csv','2026','bak/trades26_v3.csv')):
    a=pd.read_csv(src); pc='pl' if 'pl' in a.columns else 'pl_jpy'; nd=0
    for i in a.index[(a.lot.isna()|a[pc].isna())&~((a.no==617)&(y=='2026'))]:
        no=int(a.no[i]); fr=[r for r in G if r['seg'][:4]==y and r['cnt']==str(no) and r['rows'] and r['rows'][-1][4] is not None]
        if not fr:  # closed row then next row already open
            fr=[r for r in G if r['seg'][:4]==y and r['cnt']==str(no) and len(r['rows'])>1]; k=-2
        else: k=-1
        x=fr[-1]['rows'][k] if k==-2 else fr[0]['rows'][-1]; r=fr[-1] if k==-2 else fr[0]
        votes={tuple(q['rows'][k][:5]) for q in fr if dd(q)==dd(r) and len(q['rows'])==len(r['rows'])}
        old=a.loc[i,pc]; ok=pd.isna(old) or int(old)==int(x[4]); op=a.pair[i]; ok2=pd.isna(op) or op==x[0]; bad+=not(ok and ok2 and len(votes)==1)
        d=dd(r); 
        ds=a.day_start_balance[i]
        if d!=str(a.date[i])[:10]:
            ds=next(int(q['bal']) for q in G if q['seg']==r['seg'] and dd(q)==d and q['rows'][-1][4] is None)
            print('  date fix',no,a.date[i],'->',d,'start',ds)
        a.loc[i,['date','pair']]=[d,x[0]]; a.loc[i,'dir']={'B':'buy','S':'sell'}[x[1]]; a.loc[i,'lot']=x[2]; a.loc[i,pc]=x[4]; a.loc[i,'day_start_balance']=ds; a.loc[i,'pl_source']='screen29'
        print(no,d,x[:5],'r',round(x[2]/ds*1e6,3),'PL一致' if ok else f'!!{old}','' if ok2 else f'!!{op}',len(votes),r['t'])
    a.to_csv(f,index=False); print(y,len(a),'lot欠',a.lot.isna().sum(),'pl欠',a[pc].isna().sum(),'sum',a[pc].sum())
z=pd.read_csv('w25/trades.csv').query("date=='2025-02-28'"); print('2/28 first3',z.pl.head(3).sum(),'bad',bad)
