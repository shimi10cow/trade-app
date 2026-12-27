"""v4 = v3 + 14-5: no entry while an H4 or H1 correction TL is not yet broken. The correction TL (buy) = the line through the last two LOWER highs
of that timeframe after the highest high of the last 20 days; broken = an H1 close beyond the line after its 2nd point was known."""
import sys
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v3.py').read().split("yrs=sum(")[0].replace("PROM=float(sys.argv[1]) if len(sys.argv)>1 else 0.3","PROM=0.5"))
MODE=sys.argv[1] if len(sys.argv)>1 else "last2"
H1J,H1h,H1l,H1c,A1=bars('1h',60)
def corr_tl(v,t,tf):
    P=[r for r in DW[tf]['piv'][:PK[tf].searchsorted(t,'right')] if r[2]>=t-20*1440 and r[1]==v]
    if len(P)<2: return None
    k=max(range(len(P)),key=lambda q:v*P[q][3]); hs=P[k:]
    if len(hs)<2: return None
    a,b=(hs[0],hs[-1]) if MODE=="top" else (hs[-2],hs[-1])
    if v*(b[3]-a[3])>=0: return None                   # not lower highs
    return a,b
def corr_ok(v,t,tf):
    L=corr_tl(v,t,tf)
    if not L: return True
    a,b=L; sl=(b[3]-a[3])/(b[2]-a[2]); i0,i1=H1J.searchsorted(b[4]),H1J.searchsorted(t,'right')
    return any(v*(H1c[i]-(a[3]+sl*(H1J[i]-60-a[2])))>0 for i in range(i0,i1))
yrs=sum((b-a)/525600 for _,a,b in WIN)
for src,vf in (('あなたの目線',lambda n,t:uview(t)),('目線 v1',lambda n,t:at(V1[n],t))):
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(vf,name,a,b)
    ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
    for rule,keep in (('v3',lambda e:True),('v4 H4 だけ',lambda e:corr_ok(e['v'],e['te'],'H4')),('v4 H4・H1',lambda e:corr_ok(e['v'],e['te'],'H4') and corr_ok(e['v'],e['te'],'H1'))):
        K=[e for e in ent if keep(e)]
        got=[o for o in M if any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for e in K)]
        print(f"{src} {rule}: 候補 {len(K)/yrs:.0f}/年、印 {len(got)}")
    if src=='あなたの目線':
        for w in ('03-10-21','03-11-26'):
            c=[e for e in ent if f(e['te']).startswith(w[:5]) and abs(e['te']-tj)<3*1440] if (tj:=int(datetime.datetime.strptime(w,'%y-%m-%d').replace(tzinfo=datetime.UTC).timestamp()//60)) else []
            print('  ',w,'付近の候補:',[(f(e['te']),corr_ok(e['v'],e['te'],'H4'),corr_ok(e['v'],e['te'],'H1')) for e in c])
E=[]; USED.clear()
for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
for o in M:
    s=1 if o['type']=='pb' else -1; m=[e for e in ent if e['v']==s and e['t0']-4*60<=o['t1']<=e['te']+8*60]
    if m and not any(corr_ok(e['v'],e['te'],'H4') and corr_ok(e['v'],e['te'],'H1') for e in m):
        e=m[0]; L4=corr_tl(s,e['te'],'H4'); L1=corr_tl(s,e['te'],'H1')
        print('落ちた印',f(o['t1']),'買' if s>0 else '売',o.get('why'),'| H4 調整TL',(f(L4[0][2]),f(L4[1][2])) if L4 and not corr_ok(s,e['te'],'H4') else '-','| H1 調整TL',(f(L1[0][2]),f(L1[1][2])) if L1 and not corr_ok(s,e['te'],'H1') else '-')
