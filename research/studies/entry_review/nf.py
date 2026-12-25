import os,json,collections
exec(open('long20/cand_v7.py').read().split("for name,a,b in WIN: E_+=episodes(_vf,name,a,b)")[0])
import statistics as st
K=json.load(open('t_dev.json')); L=json.load(open('marks_out.json'))
near=lambda e:any(m['v']==e['v'] and abs(m['te']-e['te'])<=8*60 for m in L)
def tr(tf,t):
    S=DW[tf]['st']; k=SK[tf].searchsorted(t,'right')-1; return (S[k] if k>=0 else None)
def d1(v,t):
    s=tr('D1',t)
    if not s: return ('なし',0,0)
    a=A4[HJ.searchsorted(t,'right')-1]; j=MJ.searchsorted(t,'right')-1
    run=v*(Mc[j]-s[2])/a if s[1]==v else -s[1]*v*0
    Pd=[r for r in DW['D1']['piv'] if s[3] and r[2]>=s[3] and r[4]<=t and r[1]==-v]
    return ('同じ' if s[1]==v else '逆', len(Pd), (Mc[j]-s[2])*s[1]/a)
rows=[]
for e in K:
    v,t=e['v'],e['t0']; dd=d1(v,t); h1=tr('H1',t); h4=tr('H4',t)
    rows.append(dict(near=near(e),win=e['mfe']>=2,d1=dd[0],d1p=min(dd[1],3),d1run=dd[2],h4='同じ' if h4 and h4[1]==v else '逆',h1='同じ' if h1 and h1[1]==v else '逆',
        run4=_run4(v,t) if h4 and h4[1]==v else -1,np=npull(v,t),trig=e['trig'].replace('M15 ',''),gr=e['line'],Ra4=e['Ra4'],side='買' if v>0 else '売'))
def tab(name,key):
    T=collections.defaultdict(lambda:[0,0,0,0])
    for r in rows: k=key(r); x=T[k]; x[0]+=r['near']; x[1]+=not r['near']; x[2]+=r['win']; x[3]+=1
    print('◆',name)
    for k in sorted(T,key=str): n,fa,w,c=T[k]; print(f"   {str(k):22s} 印の近く {n:2d}/18  離れた {fa:2d}/56  | 2R 届いた {w}/{c} ({w/c:.0%})")
tab('日足ダウの向き',lambda r:r['d1'])
tab('日足（同じ向き）の押しの回数',lambda r:r['d1p'] if r['d1']=='同じ' else '逆')
tab('日足の起点からの進み ATR4',lambda r:('逆' if r['d1']=='逆' else '<5' if r['d1run']<5 else '5-10' if r['d1run']<10 else '10+'))
tab('H4 ダウ',lambda r:r['h4']); tab('H1 ダウ',lambda r:r['h1'])
tab('H4 の押しの回数',lambda r:min(r['np'],4))
tab('H4 の起点からの進み ATR4',lambda r:'逆' if r['run4']<0 else '<3' if r['run4']<3 else '3-6' if r['run4']<6 else '6+')
tab('きっかけ',lambda r:r['trig'])
tab('根拠',lambda r:'H1 推進TLだけ' if r['gr']=='推進TL H1' else ('H4/日足 TL あり' if 'H4' in r['gr'] or 'D1' in r['gr'] else '水平線だけ'))
tab('損切り幅 ATR4',lambda r:'<0.8' if r['Ra4']<0.8 else '0.8-1.3' if r['Ra4']<1.3 else '1.3+')
tab('向き',lambda r:r['side'])
tab('日足×H4',lambda r:'日足'+r['d1']+'・H4'+r['h4'])
