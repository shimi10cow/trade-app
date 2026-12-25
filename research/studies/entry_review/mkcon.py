import os,json,datetime
os.environ.update(VIEW='any',HZX='10',BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3',RUNW='9')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
K=json.load(open('e_6acd84.json'))
def find(s): return [e for e in K if f(e['te'])==s][0]
def glines(v,t,te,x,a4,strict=True):
    out=[]
    G=grounds(v,t,x,a4) if strict else None
    if strict: G=[g for g in G if alive_at(g,v,t,te)]
    else:
        G=[('hz',k,p,None) for p,k in (hz_new(v,t)+door(v,t)+twice(v,t)) if -0.4*a4<=v*(x-p)<=0.4*a4]
        G+=[('tl','推進TL '+tf,None,r) for tf in ('H1','H4') for r in PT[tf] if r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t-60) and -0.4*a4<=v*(x-lv_at(r,t))<=0.4*a4]
    for n,g in enumerate(G,1):
        if g[0]=='hz': out.append(dict(n=n,k='hz',lab=g[1],tf='H4',ta=int(t-3*1440),pa=float(g[2]),tb=int(te+8*60),pb=float(g[2]),t0=int(t-3*1440),t1=int(te+8*60),br=0))
        else: r=g[3]; out.append(dict(n=n,k='ptl',lab=g[1],tf=g[1].split()[-1],ta=int(r[2]),pa=float(r[3]),tb=int(r[4]),pb=float(r[5]),t0=int(r[2]),t1=int(te+8*60),br=0))
    return out
def neck(v,t0,te,a4,nn):
    ie=MJ.searchsorted(te,'right')-1; P=zigzag(MJ.searchsorted(t0-24*60),ie,0.5*a4)
    Q=[p for p in P if p[0]==v]; out=[]
    if Q:
        q=Q[-1]; out.append(dict(n=nn,k='hz',lab='自動のネック',tf='M15',ta=int(MJ[q[1]]-15),pa=float(q[2]),tb=int(te+2*60),pb=float(q[2]),t0=int(MJ[q[1]]-15),t1=int(te+2*60),br=0))
        if len(Q)>=2: q=Q[-2]; out.append(dict(n=nn+1,k='old',lab='その前の高値' if v>0 else 'その前の安値',tf='M15',ta=int(MJ[q[1]]-15),pa=float(q[2]),tb=int(te+2*60),pb=float(q[2]),t0=int(MJ[q[1]]-15),t1=int(te+2*60),br=0))
    return out
def item(n,grp,s,v=None,t0=None,te=None,q='',miss=False,tf='M15'):
    if not miss: e=find(s); v,t0,te=e['v'],e['t0'],e['te']
    a4=A4[HJ.searchsorted(t0,'right')-1]; i0=MJ.searchsorted(t0,'right')-1; ie=MJ.searchsorted(te,'right')-1
    x=(Ml if v>0 else Mh)[i0-3:i0+1]; x=float(x.min() if v>0 else x.max())
    L=glines(v,t0,te,x,a4,strict=not miss); L+=neck(v,t0,te,a4,len(L)+1) if not miss else []
    rn=_run4(v,t0); np_=npull(v,t0)
    pos=f"H4 の波は起点から {rn:.1f} ATR、押し {np_} 回目。"
    mk=[dict(t=int(te-15),p=float(Mc[ie]),txt=('あなたが入る所' if miss else 'ここで入った'))]
    qq=f"{grp} {n}（{'買' if v>0 else '売'}・{f(te)}）：{pos}{q}"
    return dict(id=f"EURUSD-K{t0}e{te}",t=int(te+3*60),s=int(v),when=f(te),kind=f"{grp} {n}",q=qq,text=qq,items=[],marks=mk,lns=L,
        pts=[dict(k='質問',c=[dict(t=qq,s='w')]),dict(k='線',c=[dict(t=f"{l['lab']}（{l['tf']}）",s='g') for l in L])],
        ln=dict(ta=t0,pa=0,tb=t0,pb=0,t0=t0,t1=t0,br=0,pk='-',tf=tf,dow=True))
LB={(x['v'],x['te']):x for x in json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))}
look=[]
NQ="「自動のネック」（水色）を抜けて入った。灰色の点線＝その前の高値（売りは安値）。"
look.append(item(1,'ネック','18-05-14 22:30',q=NQ+"あなたは「ネックではなく、M15 の切り上げのただの高値」と答えた所。ルール案＝「H4 が伸びた所では、ネックは M15 の切り下げた高値（＝調整が入った後の高値）だけ」。"))
for s,w in (('18-04-30 16:30','あなたは「入る」'),('03-09-10 01:45','あなたは「入る（遅い）」'),('10-09-21 17:15','あなたは「形が良い」')):
    look.append(item(len(look)+1,'ネック',s,q=NQ+f"{w}と答えた所。でも上のルール案だとここも切れてしまう。見てほしい所：ここのネックは「調整の後の高値」？ #1 との違いは何？"))
# 取りこぼし
x=[x for x in LB.values() if f(x['te'])=='10-04-13 16:00'][0]
look.append(item(5,'取りこぼし',None,v=x['v'],t0=x['te']-23*60-15,te=x['te'],miss=True,q="自動は H4 の出入口に触れて M15 ダブルボトムも出たが、入る前に H1 の終値が出入口を少し割ったので「根拠が消えた」として入らなかった。見てほしい所：この割れは「割れていない」と見る？ どのくらいまでなら許す？"))
x=[x for x in LB.values() if f(x['te'])=='18-04-20 00:00'][0]
look.append(item(6,'取りこぼし',None,v=x['v'],t0=x['te']-5*60-30,te=x['te'],miss=True,q="あなたは「H4 推進TL が割れている・H1 の転換・その前のネック（ボックス）から M15 の転換で売り」と答えた所。自動は H1 推進TL に触れたが、その線が 2 回以上割れていて根拠にしなかった。H1 のネック（ボックス）の線は自動にない。見てほしい所：根拠にした線（ネック・ボックス）を引いてほしい。"))
# H1 strong decline DB
look.append(item(7,'強い下げの後','18-05-16 01:30',q=NQ+"あなたは「H1 の下げが強い時の M15 ダブルボトムはなし」と答えた所。自動は M15 ダウ転換として入った（12 時間の下げは IMPX の 3 ATR に届かず）。見てほしい所：何をもって「強い下げ」と見る？（H1 の大陰線の数・下げの角度・H1 推進TL を割った、など）"))
# H1 neck #6
e=find('18-03-09 22:15') if any(f(e['te'])=='18-03-09 22:15' for e in K) else None
if e: look.append(item(8,'H1 ネック','18-03-09 22:15',q="あなたは「H4 の 2回止まった水平線の定義がおかしい。H1 の上の安値（ダブルトップ、03-07 17:00・03-08 20:00 の 3 点）を見てほしい」と答えた所。見てほしい所：根拠にする H1 の線を引いてほしい（#6 と同じ種類なら、まとめてルールにする）。"))
# 2003 #6 position
look.append(item(len(look)+1,'位置','03-10-09 08:45',tf='H4',q="あなたは前に「ダウの点の取り方が悪く、H4 を『初め』と見ている。H4 推進TL が生きている＝トレンドはずっと続いている → 遅い、5 波以上」、今回は「形が良い」と答えた所。自動は上の数え方（押し 0 回目）。見てほしい所：H4 の波の起点はどこ（△）？ 何波目？"))
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
for x in look: print(x['kind'],x['when'],[l['lab'] for l in x['lns']])
