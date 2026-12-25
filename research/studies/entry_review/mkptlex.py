exec(open('ptlex.py').read().split("# overlap")[0])
J4=BAR
want=[('03-09-03 10:00','03-09-15 14:00'),('10-03-26 03:00','10-03-30 02:00'),('10-03-26 03:00','10-03-31 10:00'),('18-02-16 11:00','18-02-22 03:00'),('18-04-06 14:00','18-04-13 18:00'),('18-04-19 14:00','18-04-25 02:00')]
sel=[]
for o,s2 in want:
    c=[e for e in EX if e[1]=='H4' and f(e[2][0])==o and f(e[2][2])==s2]
    if c: sel.append(c[0])
def val(x,t): return x[1]+(x[3]-x[1])*(t-x[0])/(x[2]-x[0])
look=[]
for n,(k,tf,x,y) in enumerate(sel):
    L=BAR[tf][5]; J,h,l,c,A,_=BAR[tf]; up=x[4]>0
    ib=J.searchsorted(x[5]); 
    lns=[dict(n=1,k='ptl',tf=tf,ta=x[0],pa=x[1],tb=x[2],pb=x[3],t0=x[0],t1=0,br=x[5])]
    marks=[dict(t=x[5]-L,p=round(float(val(x,x[5]-L)),5),txt='(1) が割れた')]
    if k=='redraw':
        lns.append(dict(n=2,k='ptl',tf=tf,ta=y[0],pa=y[1],tb=y[2],pb=y[3],t0=y[0],t1=(y[5] or y[6])+3*1440,br=y[5] or 0))
        i=J.searchsorted(y[6]); marks.append(dict(t=y[6]-L,p=float(h[i] if up else l[i]),txt='新高値' if up else '新安値'))
        marks.append(dict(t=y[2],p=y[3],txt='(2) の 2 点目'))
        q=(f"例 {n+1}（{tf}・{'上昇' if up else '下降'}）：(1) の推進TL が {f(x[5])} に割れた。その後 {'新高値' if up else '新安値'}（{f(y[6])}）を付けたので、"
           f"自動は起点はそのまま (2) へ緩く引き直した。① (1) が割れてから{'新高値' if up else '新安値'}までの間、推進TL は「割れた」と見る？「まだ生きている」と見る？ ② (2) の引き直しは合っている？")
        t=y[6]+2*1440
    else:
        nh=None
        marks.append(dict(t=y[2],p=y[3],txt='次の線の 2 点目'))
        q=(f"例 {n+1}（{tf}・{'上昇' if up else '下降'}）：(1) の推進TL が {f(x[5])} に割れて、その後 {'新高値' if up else '新安値'}を付けなかった（自動は「本当に割れた」とする）。"
           f"① この割れは「割れた」でいい？ ② 割れたと決めたのはどの足・どの理由（割れの深さ・本数・その後の戻り など）？")
        t=x[5]+3*1440
    lns[0]['t1']=int(t)+2*1440
    if len(lns)>1: lns[1]['t1']=max(lns[1]['t1'],int(t)+2*1440)
    iid=f"EURUSD-B{x[0]}e{x[2]}"
    look.append(dict(id=iid,t=int(t),s=int(x[4]),when=f"例 {n+1}",kind=f"推進TL の割れ・例 {n+1}（{tf}）",q=q,text=q,items=[],marks=marks,lns=lns,
        pts=[dict(k='質問',c=[dict(t=q,s='w')]),dict(k='見てほしい所',c=[dict(t=m['txt']+' '+f(m['t']),s='g') for m in marks])],
        ln=dict(ta=x[0],pa=0,tb=x[0],pb=0,t0=x[0],t1=x[0],br=0,pk='-',tf=tf,dow=True)))
    print(k,tf,f(x[0]),f(x[2]),f(x[5]),'→',f(y[2]),f(y[6]))
D=json.load(open('review/data/check_EURUSD.json'))
old=[x for x in json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/check/check_20261225_viewopp15.json'))['look'][11:]]
D['look']=look+old
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
print(len(D['look']))
