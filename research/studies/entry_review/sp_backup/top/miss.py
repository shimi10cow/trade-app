import os,json,datetime
os.environ.update(VIEW='any',HZX='10',BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3',RUNW='9')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
for s in ['18-03-30 16:45','18-04-10 16:30','10-04-13 16:00','18-04-20 00:00']:
    x=[x for x in L if f(x['te'])==s][0]; v=x['v']; T=x['te']
    print('====',s,'買' if v>0 else '売','H4ダウ',h4tr(T),'stage',stage(v,T),'押し',npull(v,T))
    seen=set()
    for i in range(MJ.searchsorted(T-3*1440),MJ.searchsorted(T+60)):
        if i%4: continue
        t=int(MJ[i]); a4=A4[HJ.searchsorted(t,'right')-1]; xx=(Ml if v>0 else Mh)[i-3:i+1]; xx=xx.min() if v>0 else xx.max()
        allv=levels(v,t); hit=[(p,k) for p,k in allv if -0.3*a4<=v*(xx-p)<=0.3*a4]
        if not hit: continue
        key=tuple(sorted(set(k for _,k in hit)))
        r=trig(v,t,t+2*1440,hit[0][0],a4)
        e=dict(v=v,t0=t,te=r[0] if r else t+2*1440,trig=(r[1] if r else '時間切れ'),line='',a4=a4)
        ok=e['trig'] not in('失敗','時間切れ') and _accept(e)
        why=''
        if not ok and e['trig'] not in('失敗','時間切れ'):
            if not ct_ok(v,e['te'],'H4',t): why='H4調整TL未割れ'
            elif not ct_ok(v,e['te'],'H1',t): why='H1調整TL未割れ'
            elif BR and not (stage(v,t)!='伸び切り' or h4ct_broken(v,t,e['te'])): why='伸び切り'
            else:
                i0=MJ.searchsorted(t-4*60); ie=MJ.searchsorted(e['te'],'right')-1; x_=(Ml if v>0 else Mh)[i0:ie+1]
                if v*(Mc[ie]-(x_.min() if v>0 else x_.max()))>RUNMAX*a4: why='RUNMAX(底から遠い)'
                elif RUNW and _run4(v,t)>=RUNW: why='RUNW'
                else:
                    ii=MJ.searchsorted(t,'right')-1; x2=(Ml if v>0 else Mh)[ii-3:ii+1]; x2=float(x2.min() if v>0 else x2.max())
                    G=grounds(v,t,x2,a4); Ga=[g for g in G if alive_at(g,v,t,e['te'])]
                    why='根拠なし(grounds)' if not G else ('根拠が入る前に消えた' if not Ga else 'FX3(初めでも水平でもない)')
        if e['trig'] not in('失敗','時間切れ') and not ok:
            for nm,env in (('RUNW','RUNW'),('RUNMAX','RUNMAX'),('FX','FX'),('BR','BR')):
                pass
        print(' ',f(t),key,'→',e['trig'],f(e['te']),'採用' if ok else '不採用:'+why, 'stage',stage(v,t),'run',round(_run4(v,t),1))
    near=[(f(p[0]),round(p[1],5) if False else k) for p,k in [((t,0),k) for t,k in []]]
