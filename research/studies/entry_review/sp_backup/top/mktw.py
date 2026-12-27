import os
os.environ['TWICE']='1'
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
def tw_info(e):
    v,t=e['v'],e['t0']; a=A4[HJ.searchsorted(t,'right')-1]; j=HJ.searchsorted(t,'right')-1
    k=T4.searchsorted(t,'right')-1
    for _ in range(2):
        d=S4[k][1]
        while k>0 and S4[k-1][1]==d: k-=1
        if _==0 and k>0: k-=1
    st=S4[k][3] or S4[k][0]
    ii=MJ.searchsorted(t,'right')-1; xx=(Ml if v>0 else Mh)[ii-3:ii+1]; xx=xx.min() if v>0 else xx.max()
    out=[]
    for p,kd in twice(v,t):
        if not (-0.3*a<=v*(xx-p)<=0.3*a): continue
        P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-v and r[2]>=t-120*1440 and abs(r[3]-p)<=0.3*a]
        k0=HJ.searchsorted(P[0][2],'right'); cr=[HJ[i] for i in range(k0,j+1) if v*(Hc[i]-p)<-0.3*a]
        inn=[r for r in P if r[2]>=st]
        cr2=[c for c in cr if inn and c>=inn[0][2]]; ok=len(inn)>=2 and not cr2
        out.append((p,P,cr2,st,ok,len(inn)))
    return out
K=json.load(open('tw_TWICE=1.json')); K=[e for e in K if '2回' in e['line']]
lab={(x['v'],x['te']):x['label'] for x in json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))}
look=[]
for n,e in enumerate(K,1):
    x=item3(n,e); I=tw_info(e)
    for p,P,cr,st,ok,ni in I:
        pts='・'.join(datetime.datetime.fromtimestamp(r[2]*60,datetime.UTC).strftime('%m-%d %H時') for r in P)
        why=('今の条件でも残る' if ok else '今の条件では消える：'+('止まった点が今・1 つ前の H4 トレンドの中に '+str(ni)+' つしかない（古い点）' if ni<2 else 'トレンドの中の 1 つ目の点の後、H4 終値で明確にまたいだ（'+f(cr[0])+'）'))
        x['pts'].insert(1,dict(k='2回止まった',c=[dict(t=f"{p:.5f}：止まった H4 の点 {pts}（今・1 つ前の H4 トレンドの始まり {f(st)}）。{why}",s='w' if ok else 'b')]))
    a=[lab[k] for k in lab if k[0]==e['v'] and abs(k[1]-e['te'])<=240]
    x['pts'][0]['c'][0]['t']=f"【2回止まった {n}】自動は H4 の『2回止まった線』を根拠に{'買う' if e['v']>0 else '売る'}。聞きたい事：この線は根拠として効いている？"+(f"（前の答え：{'入る' if a[0]==1 else '見送る' if a[0]==0 else 'どちらでも'}）" if a else '')
    x['q']=x['text']=x['pts'][0]['c'][0]['t']; x['id']=x['id']+'-W'; look.append(x)
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
for x in look: print(x['when'],'|',x['pts'][1]['c'][0]['t'])
