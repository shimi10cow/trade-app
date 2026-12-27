exec(open('nk.py').read().split("K=json.load")[0])
for s,v in (('03-11-11 08:30',-1),('18-03-29 20:00',1),('10-06-30 19:15',1)):
    K=json.load(open('tw_TWICE=1.json')); e=[e for e in K if f(e['te'])==s][0]; t=e['t0']; a=A4[HJ.searchsorted(t,'right')-1]
    k=T4.searchsorted(t,'right')-1; d=S4[k][1]; kk=k
    while kk>0 and S4[kk-1][1]==d: kk-=1
    print(s,'買' if v>0 else '売','H4トレンド',d,'始まり',f(S4[kk][0]),'起点',f(S4[kk][3]) if S4[kk][3] else None, e['line'])
    os.environ['TWICE']='1'
    for p,kd in twice(v,t):
        P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-v and r[2]>=t-120*1440 and abs(r[3]-p)<=0.3*a]
        print('   ',round(p,5),[f(r[2]) for r in P])
print('---')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
K=json.load(open('tw_TWICE=1.json'))
for x in sorted(L,key=lambda x:x['te']):
    if x['label'] is None: continue
    c=[e for e in K if e['v']==x['v'] and abs(e['te']-x['te'])<=240 and '2回' in e['line']]
    if not c: continue
    e=c[0]; v,t=e['v'],e['t0']; a=A4[HJ.searchsorted(t,'right')-1]; j=HJ.searchsorted(t,'right')-1
    ii=MJ.searchsorted(t,'right')-1; xx=(Ml if v>0 else Mh)[ii-3:ii+1]; xx=xx.min() if v>0 else xx.max()
    for p,kd in twice(v,t):
        if not (-0.3*a<=v*(xx-p)<=0.3*a): continue
        xc=[int((np.diff(np.sign(Hc[max(0,j-n):j-2]-p))!=0).sum()) for n in (60,120,180)]
        P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-v and r[2]>=t-120*1440 and abs(r[3]-p)<=0.3*a]
        span=round((t-P[0][2])/1440)
        print(x['label'],f(x['te']),'買' if v>0 else '売','横切り10/20/30日',xc,'点',len(P),'最初の点から',span,'日')
