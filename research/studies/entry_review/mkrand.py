import os
os.environ.update(OPP='1',LH='2',LHRUN='3')
exec(open('mkcon.py').read().split("look=[]\ndef gl")[0])
import random
def piv_near(v,t,p,a4,kind):
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-120*1440 and abs(r[3]-p)<=0.3*a4]
    if kind=='砦': P=[r for r in P if r[1]==-v][-1:]
    return P[-3:]
def glines(v,t,te,x,a4,strict=True):
    out=[]; mk=[]
    G=[g for g in grounds(v,t,x,a4) if alive_at(g,v,t,te)]
    for n,g in enumerate(G,1):
        if g[0]=='hz':
            P=piv_near(v,t,g[2],a4,g[1]); ta=int(min([r[2] for r in P],default=t-3*1440))
            out.append(dict(n=n,k='hz',lab=f"{g[1]} {g[2]:.5f}",tf='H4',ta=ta,pa=float(g[2]),tb=int(te+8*60),pb=float(g[2]),t0=ta,t1=int(te+8*60),br=0))
            mk+=[dict(t=int(r[2]),p=float(r[3]),txt='反発') for r in P]
        else: r=g[3]; out.append(dict(n=n,k='ptl',lab=g[1],tf=g[1].split()[-1],ta=int(r[2]),pa=float(r[3]),tb=int(r[4]),pb=float(r[5]),t0=int(r[2]),t1=int(te+8*60),br=0))
    return out,mk
def item2(n,e):
    v,t0,te=e['v'],e['t0'],e['te']
    a4=A4[HJ.searchsorted(t0,'right')-1]; i0=MJ.searchsorted(t0,'right')-1; ie=MJ.searchsorted(te,'right')-1
    x=(Ml if v>0 else Mh)[i0-3:i0+1]; x=float(x.min() if v>0 else x.max())
    L,mk=glines(v,t0,te,x,a4); L+=neck(v,t0,te,a4,len(L)+1)
    for l in L:
        if l['lab'] in('自動のネック',): l['lab']='M15 ネック（抜けたら入る）'
    L=[l for l in L if not l['lab'].startswith('その前')]
    _s=set(); mk=[m for m in mk if not (m['t'] in _s or _s.add(m['t']))]
    mk.append(dict(t=int(te-15),p=float(Mc[ie]),txt='ここで入る'))
    side='買' if v>0 else '売'; gr='・'.join(l['lab'] for l in L if 'ネック' not in l['lab'])
    q=(f"【抜き打ち {n}】自動はここで{side}る。根拠：{gr}。きっかけ：{e['trig']}。"
       f"水平線は反発した H4 の点（「反発」の印）から引いている。チャートは H1 で開く（M15 の形は M15、反発の点は H4 に切り替えて）。聞きたい事：入る／見送る？ 根拠の線は合っている？")
    return dict(id=f"EURUSD-K{t0}e{te}",t=int(te+3*60),s=int(v),when=f(te),kind=f"抜き打ち {n}",q=q,text=q,items=[],marks=mk,lns=L,
        pts=[dict(k='質問',c=[dict(t=q,s='w')]),dict(k='根拠',c=[dict(t=gr,s='g')]),dict(k='きっかけ',c=[dict(t=e['trig'],s='g')])],
        ln=dict(ta=t0,pa=0,tb=t0,pb=0,t0=t0,t1=t0,br=0,pk='-',tf='H1',dow=True))
K=json.load(open('q2_LHRUN=3.json'))
lab=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
LT=[(x['v'],x['te']) for x in lab]
U=[e for e in K if not any(v==e['v'] and abs(t-e['te'])<=2*1440 for v,t in LT)]
random.seed(1225); S=sorted(random.sample(U,10),key=lambda e:e['te'])
look=[item2(i+1,e) for i,e in enumerate(S)]
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
print(len(K),len(U))
for x in look: print(x['kind'],x['when'],'買' if x['s']>0 else '売',x['pts'][1]['c'][0]['t'],'|',x['pts'][2]['c'][0]['t'],len(x['marks']))
