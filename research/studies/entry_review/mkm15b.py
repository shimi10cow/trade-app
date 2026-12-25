import os,json,datetime
os.environ.update(VIEW='any',HZX='10',BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3',RUNW='9',DBPOS='5')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
K=json.load(open('d_2863d6.json'))
EX=[('18-03-29 20:00','切った'),('18-03-30 11:30','切った'),('10-06-24 22:30','切った'),('10-09-21 17:15','切った'),
    ('18-05-14 22:30','まだ入る'),('03-10-09 08:45','まだ入る')]
look=[]
for n,(s,st) in enumerate(EX,1):
    e=[e for e in K if f(e['te'])==s][0]; v,t0,te=e['v'],e['t0'],e['te']
    a4=A4[HJ.searchsorted(t0,'right')-1]; i0=MJ.searchsorted(t0,'right')-1; ie=MJ.searchsorted(te,'right')-1
    x=(Ml if v>0 else Mh)[i0-3:i0+1]; x=float(x.min() if v>0 else x.max())
    G=[g for g in grounds(v,t0,x,a4) if alive_at(g,v,t0,te)]
    k=T4.searchsorted(t0,'right')-1; rn=0.0
    if S4[k][1]==v:
        while k>0 and S4[k-1][1]==v: k-=1
        rn=v*(Mc[ie]-S4[k][2])/a4
    np_=npull(v,t0)
    lns=[]; nn=1
    for g in G:
        if g[0]=='hz': lns.append(dict(n=nn,k='hz',lab=g[1],tf='H4',ta=int(t0-3*1440),pa=float(g[2]),tb=int(te+8*60),pb=float(g[2]),t0=int(t0-3*1440),t1=int(te+8*60),br=0))
        else:
            r=g[3]; lns.append(dict(n=nn,k='ptl',lab=g[1],tf=g[1].split()[-1],ta=int(r[2]),pa=float(r[3]),tb=int(r[4]),pb=float(r[5]),t0=int(r[2]),t1=int(te+8*60),br=0))
        nn+=1
    P=zigzag(MJ.searchsorted(t0-24*60),ie+1,0.5*a4)
    lows=[p for p in P if p[0]==-v]; R_=[p for p in P if p[0]==v and lows and p[1]<lows[-1][1]]
    if R_:
        r=R_[-1]; lns.append(dict(n=nn,k='hz',lab='M15 ネック',tf='M15',ta=int(MJ[r[1]]-15),pa=float(r[2]),tb=int(te+3*60),pb=float(r[2]),t0=int(MJ[r[1]]-15),t1=int(te+3*60),br=0))
    marks=[dict(t=int(te-15),p=float(Mc[ie]),txt='ここで入った')]
    side='買' if v>0 else '売'; gl='・'.join(g[1] for g in G) or e['line']
    if st=='切った':
        q=(f"新しいルールで切った所 {n}（{side}・{s}）：根拠は {gl}、きっかけは {e['trig']}。"
           f"H4 の波は起点から {rn:.1f} ATR 進み、押し {np_} 回目。ルール＝「H4 で押しが 1 回以上ある、または 5 ATR 以上進んでいたら、ただの M15 ダブルボトム（トップ）では入らない」。"
           f"見てほしい所：切ってよかった？（ここは強く動き出す所で、形が多少悪くても入るべき所？）")
    else:
        q=(f"まだ入ってしまう所 {n}（{side}・{s}）：あなたは「見送る」と答えた所。根拠は {gl}、きっかけは {e['trig']}。"
           f"H4 の波は起点から {rn:.1f} ATR 進み、押し {np_} 回目。M15 ダウ転換なので新しいルールでは切れない。"
           f"見てほしい所：これも「走りすぎ」？ それとも M15 の形の問題？ 本当はどこで入る（△）？")
    look.append(dict(id=f"EURUSD-M{t0}e{te}",t=int(te+3*60),s=int(v),when=f"{s}",kind=f"M15 の位置 {n}（{st}）",q=q,text=q,items=[],marks=marks,lns=lns,
        pts=[dict(k='質問',c=[dict(t=q,s='w')]),dict(k='線',c=[dict(t=f"{l['lab']}（{l['tf']}）",s='g') for l in lns])],
        ln=dict(ta=t0,pa=0,tb=t0,pb=0,t0=t0,t1=t0,br=0,pk='-',tf='M15',dow=True)))
    print(n,s,st,side,gl,e['trig'],round(rn,1),np_,[l['lab'] for l in lns])
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
