"""12/24 user: line check list. H4 / D1 auto lines (propulsion, correction) alive at the user's 2010 marks, the doubtful ones first."""
import json,datetime,numpy as np,pandas as pd,sys
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
yr=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).year
P=json.load(open(f'{SP}/review/data/ptl_EURUSD.json')); C=json.load(open(f'{SP}/review/data/ctl_EURUSD.json'))
PV={tf:sorted(json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['piv'],key=lambda r:r[2]) for tf in ('H4','D1')}
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); X=m.resample('4h').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
J=np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); pc=X.c.shift(); A4=pd.concat([X.h-X.l,(X.h-pc).abs(),(X.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
M=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o['type'] in('pb','ps') and not o.get('del') and yr(o['t1'])==2010]
seen={}; items=[]
JUDGED={o.get('pk') for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o.get('src') in('ptl','ctl')}
for o in sorted(M,key=lambda o:o['t1']):
    s=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[J.searchsorted(t,'right')-1]; why=o.get('why') or []
    for kd,D in (('推進TL',P),('調整TL',C)):
        for tf in ('D1','H4'):
            for r in D[tf]:
                if not (r[0]<=t<r[1]): continue
                key=(kd,tf,r[2],r[4])
                if (('c:' if kd=='調整TL' else '')+f'{tf}:{r[2]}:{r[4]}') in JUDGED: continue
                kind=-1 if r[3]<r[5] else 1
                skip=sum(1 for q in PV[tf] if q[1]==kind and r[2]<q[2]<r[4])
                ia,ib,ic=J.searchsorted(r[2]),J.searchsorted(r[4]),J.searchsorted(t,'right')-1
                lv=r[3]+(r[5]-r[3])*(ic-ia)/max(1,ib-ia); d=abs(o['p1']-lv)/a4
                reasons=[]
                if skip: reasons.append(f'あいだの山谷を {skip} つ飛ばして引いている')
                if kd=='推進TL' and r[6]==s and d<=0.5 and '推進TL' not in why: reasons.append('印がこの線の近くにあるが、理由に推進TL がない')
                if kd=='推進TL' and r[6]==s and d>0.5 and '推進TL' in why: reasons.append(f'理由は推進TL だが、この線から {d:.1f}ATR 離れている（別の線を見ていた？）')
                if kd=='調整TL' and not r[7] and r[6]!=s: pass
                if kd=='調整TL' and r[6]==s and (not r[7] or r[7]>t): reasons.append('印の時点でこの調整TL はまだ割れていない（調整が終わっていない扱い）')
                if not reasons: continue
                it=seen.get(key)
                if it: it['why2']+= [f"{f(t)} の印：" + '、'.join(reasons)]; continue
                it=dict(key=key,r=r,tf=tf,kd=kd,t=t,s=s,why2=[f"{f(t)} の印（{'買' if s>0 else '売'}）：" + '、'.join(reasons)],skip=skip)
                seen[key]=it; items.append(it)
items.sort(key=lambda it:-(len(it['why2'])+it['skip']))
L=[]
for it in items[:15]:
    r=it['r']; tf='日足' if it['tf']=='D1' else 'H4'
    q=(f"{tf} の{it['kd']}（自動）。チャートに紫の太線で出しています（{f(r[2])} と {f(r[4])} を結ぶ線、出ていた間だけ。割れた後は点線）。気になった理由：" + ' ／ '.join(it['why2']) +
       "。「効いてる」「いらない」「直す」のどれか（直すなら、どこを結ぶか一言か、線を引いてください）")
    pk=('c:' if it['kd']=='調整TL' else '')+f"{it['tf']}:{r[2]}:{r[4]}"
    L.append(dict(id=f"EURUSD-T{'C' if it['kd']=='調整TL' else 'P'}{it['tf']}{r[2]}x{r[4]}",t=int(it['t']),s=it['s'],kind=f"線の確認（{tf} {it['kd']}）",q=q,text=q,items=[[it['kd'],True]],
                  ln=dict(ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=r[1],br=r[7],pk=pk)))
    print(L[-1]['kind'],f(r[2]),'→',f(r[4]),'|',' ／ '.join(it['why2']))
Pf=f'{SP}/review/data/check_EURUSD.json'; Jc=json.load(open(Pf)); Jc['look']=L   # 12/24 user: only what needs looking at now (earlier items' answers stay in the whynot collection); json.dump(Jc,open(Pf,'w'),ensure_ascii=False)
print(len(items),'本のうち',len(L),'本')
