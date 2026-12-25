exec(open('stg9.py').read().split("N=json.load")[0])
K=json.load(open('p4g_VIEW_any_PTF.json'))+json.load(open('hx_HZX=10.json'))+json.load(open('view_u.json'))
EX=[('18-03-28 02:00','悪い','比較 7「普通に上がってきただけ。H1 の大きな下落の後のダブルボトム」'),
    ('18-04-26 05:45','悪い','比較 8「M15 の下降の途中で入っているだけ。切り上げて調整が入り、それを否定して入ってほしい」'),
    ('18-05-16 01:30','悪い','目線と逆 #13「H1 の下げが強い時の M15 ダブルボトムはなし」'),
    ('18-05-14 22:30','悪い','目線と逆 #12「H1 でだらだら上がってきただけ。M15 で切り下げて調整TL が引けるくらい抜けてから」'),
    ('18-05-16 15:00','良い','目線と逆 #14「M15 TL 上抜け・M15 ダウ転換。H4 の砦を背に」'),
    ('03-09-17 17:00','良い','2003 #3「完璧」'),
    ('10-07-12 15:30','良い','目線と逆 #4「悪くない（もう一つ早くても）」'),
    ('10-04-09 22:45','良い','2010 の答え「入る」'),
    ('18-04-20 22:00','良い','目線と逆 #11「入り方は非常に良い（少し遅い）」')]
look=[]
import glob
TRG={}
for fn in glob.glob('/home/user/trade-app/research/studies/entry_review/trendline_data/check/*.json'):
    for x in json.load(open(fn)).get('look',[]):
        for r in x.get('pts',[]):
            if r['k']=='きっかけ' and r['c']: TRG[x['id'].split('e')[-1].rstrip('c')]=r['c'][0]['t'].split(' 入る')[0]
for n,(s,gb,why) in enumerate(EX,1):
    c=[e for e in K if f(e['te'])==s]
    if not c: print('なし',s); continue
    e=c[0]; v,t0,te=e['v'],e['t0'],e['te']
    a4=A4[HJ.searchsorted(t0,'right')-1]; a=MJ.searchsorted(t0-24*60); ie=MJ.searchsorted(te,'right')-1
    P=zigzag(a,ie+1,0.5*a4)
    lns=[]
    lows=[p for p in P if p[0]==-v]; R_=[p for p in P if p[0]==v and lows and p[1]<lows[-1][1]]
    marks=[dict(t=int(t0),p=float((Ml if v>0 else Mh)[MJ.searchsorted(t0,'right')-1]),txt='エリアに触れた'),dict(t=int(te-15),p=float(Mc[ie]),txt='ここで入る')]
    marks+=[dict(t=int(MJ[p[1]]-15),p=float(p[2]),txt=('山' if p[0]>0 else '谷')) for p in P]
    if R_:
        r=R_[-1]; lns.append(dict(n=90,k='hz',lab='戻り高値' if v>0 else '戻り安値',tf='M15',ta=int(MJ[r[1]]-15),pa=float(r[2]),tb=int(te),pb=float(r[2]),t0=int(MJ[r[1]]-15),t1=int(te+6*60),br=0))
    side='買' if v>0 else '売'
    q=(f"M15 の形 {n}（{side}）：自動は {TRG.get(str(te),'M15 の転換')} で {s} に入った。あなたの答えは「{gb}」：{why}。"
       f"丸の「山・谷」＝自動が見た M15 の波（0.5 ATR4 のジグザグ）、水色＝自動が抜けたら入る{'戻り高値' if v>0 else '戻り安値'}。"
       f"見てほしい所：① M15 の形のどこが良い／悪い？ ② 本当はどこで入る（△）？どんな形になったら入る？")
    look.append(dict(id=f"EURUSD-M{t0}e{te}",t=int(te+3*60),s=int(v),when=f"形 {n}",kind=f"M15 の形 {n}（{gb}）",q=q,text=q,items=[],marks=marks,lns=lns,
        pts=[dict(k='質問',c=[dict(t=q,s='w')]),dict(k='きっかけ',c=[dict(t=f"{TRG.get(str(te),'-')}・根拠 {e['line']}",s='g')])],
        ln=dict(ta=t0,pa=0,tb=t0,pb=0,t0=t0,t1=t0,br=0,pk='-',tf='M15',dow=True)))
    print(n,s,gb,TRG.get(str(te)),len(P))
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
