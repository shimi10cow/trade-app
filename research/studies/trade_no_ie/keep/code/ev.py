import pandas as pd,numpy as np,datetime as dt,pickle
S=pd.read_pickle('mae.pkl').reset_index(drop=True); R=pickle.load(open('evt.pkl','rb')); h=pd.read_pickle('ffh.pkl')
bd={(t.tz_convert('Europe/London')+pd.Timedelta(hours=k)).date() for t in h[(h.Currency=='GBP')&(h.Event=='Official Bank Rate')].t for k in(0,)}
R['英中銀']={d:z for d,z in R['英中銀'].items() if d in bd or d-dt.timedelta(1) in bd}
R['日銀']={t.tz_convert('Asia/Tokyo').date():pd.Timestamp(t.tz_convert('Asia/Tokyo').date()).tz_localize('Asia/Tokyo')+pd.Timedelta(hours=12) for t in h[(h.Currency=='JPY')&(h.Event=='BOJ Press Conference')].t}
print({k:len(v) for k,v in R.items()})
cur={'米雇用統計':None,'米CPI':None,'FOMC':None,'欧州中銀':'EUR','英中銀':'GBP','日銀':'JPY'}
S['ev']='' ; lab=np.full(len(S),'',object); aft=np.full(len(S),'',object)
for k,v in R.items():
    e=np.sort([int(z.timestamp()) for z in v.values()]); a=S.t0.values; b=S.t1.values; i=np.searchsorted(e,a); hit=(i<len(e))&(e[np.minimum(i,len(e)-1)]<b); m=np.array([cur[k] is None or cur[k] in p for p in S.pair]); m|=(S.pair=='NASDAQ100').values&(k in('欧州中銀',)); hit&=m
    lab[hit&(lab=='')]=k; pr=(i>0)&(a-e[np.maximum(i-1,0)]<=3*3600)&m; aft[pr&(aft=='')]=k
S['ev']=lab; S['af']=aft; Q=S[[d<=dt.date(2025,4,4) for d in S.date]].copy(); Q['p']=Q.pl/1e4
S.to_pickle('ev.pkl')
def st(x): w=x.p; return f"{len(x):5d}件 勝率{(w>0).mean()*100:3.0f}% PF{w[w>0].sum()/-w[w<0].sum() if (w<0).any() else np.nan:.2f} 合計{w.sum():+7.1f}万 1件{w.mean()*1e4:+6.0f}円"
print('発表をまたぐ',st(Q[Q.ev!=''])); print('またがない  ',st(Q[Q.ev==''])); print('発表の3時間以内に入る',st(Q[Q.af!='']))
for k in cur: print(' ',k,'またぐ',st(Q[Q.ev==k]))
y=np.array([d.year for d in Q.date])
for t,m in(('2011-18',y<2019),('2019-25',y>=2019)): print(t,'またぐ',st(Q[(Q.ev!='')&m]),'| またがない',st(Q[(Q.ev=='')&m]))
o=[]
for n,g in Q.groupby('s'):
    a,b=g[(g.ev!='')|(g.af!='')],g[(g.ev=='')&(g.af=='')]; f=lambda x:(len(x),round((x.p>0).mean()*100) if len(x) else 0,round(x.p.sum(),1),round(x.p.mean()*1e4) if len(x) else 0); o.append((n,*f(a),*f(b)))
print(pd.DataFrame(o,columns='記号 発表件 勝率 合計 1件円 他件 他勝率 他合計 他1件円'.split()).to_string(index=False))
def dd(x): e=x.sort_values('date').groupby('date').p.sum().cumsum(); return round((e.cummax().clip(lower=0)-e).max(),1)
print('全体',round(Q.p.sum()),'DD',dd(Q)); z=Q[(Q.ev=='')&(Q.af=='')]; print('発表を全部休む',round(z.p.sum()),'DD',dd(z)); z=Q[(Q.ev=='')]; print('またぐ時だけ休む',round(z.p.sum()),'DD',dd(z))
s=Q[Q.s=='S']; print('S 発表別', {k:(len(g),round(g.p.sum(),1)) for k,g in s.groupby(np.where(s.ev!='',s.ev,np.where(s.af!='',s.af+'後','なし')))})
big=Q[(Q.pair!='NASDAQ100')&(Q.mae>=150)]; print('150pips以上逆行',len(big),'うち発表がらみ',((big.ev!='')|(big.af!='')).sum(),(big.ev.where(big.ev!='',big.af)).value_counts().to_dict())
