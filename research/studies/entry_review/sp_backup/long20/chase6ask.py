"""Page check list: 12 of the user's marks with the automatic M15 leg reading drawn on the chart (wave start, leg starts, lower highs)."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/chase6.py').read().split("if __name__")[0])
def legs2(v,tw,W,t,a4):
    """same as legs() but also returns the lower highs that ended each leg"""
    r=trig(v,tw,t,W,a4)
    if not r or r[1]=='失敗': return [],[]
    L=[r[0]]; LH=[]; i=MJ.searchsorted(r[0],'right'); i1=MJ.searchsorted(t,'right'); c=Mc*v
    while i<i1:
        tt=MJ[i]; P=[q for q in PM[:PMK.searchsorted(tt,'right')] if q[2]>=L[-1]-4*60 and q[1]==v]
        lh=None
        for a,b in zip(P,P[1:]):
            if b[2]>L[-1] and v*(b[3]-a[3])<0: lh=b
        if lh is not None:
            j=i
            while j<i1 and c[j]<=lh[3]*v: j+=1
            LH.append(lh)
            if j>=i1: break
            L.append(int(MJ[j])); i=j+1; continue
        i+=1
    return L,LH
def px(t): j=MJ.searchsorted(t,'right')-1; return float(Mc[j])
L=[]; cnt={}
for o in sorted(M,key=lambda o:o['t1']):
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    I=info(v,t,t-8*60,a4); k=I['脚']
    if cnt.get(k,0)>=3: continue
    cnt[k]=cnt.get(k,0)+1
    tw,W=wave(v,t-8*60,t); T,LH=legs2(v,tw,W,t+15,a4)
    pts=[dict(t=int(tw)-15,p=float(W),k='w')]+[dict(t=int(x)-15,p=px(x),k='leg',n=n+1) for n,x in enumerate(T)]   # M15 times here are bar closes; the page draws at bar opens+[dict(t=int(h[2]),p=float(h[3]),k='lh') for h in LH]
    q=(f"あなたの印（{'買い' if v>0 else '売り'}）。チャートに自動の読みを描いています：● 波の始まり、▲ 脚の始まり（番号つき）、× 脚を終わらせた切り下げ。"
       f"自動ではこの印は「{k}」" + (f"（その脚の始まりから {I['遅れ']:.1f} 時間後）" if k!='まだ転換前' else '') +
       "。● ▲ × の場所と、同じエントリー／別エントリーの判定が合っているか見てください。違えば正しい場所を一言")
    L.append(dict(id=f"EURUSD-L{int(t)}",t=int(t),s=v,kind='M15 の脚の数え方の確認',q=q,text=q,items=[[k,True]],pts=pts))
P=f'{SP}/review/data/check_EURUSD.json'; J=json.load(open(P)); J['look']=L+[x for x in J['look'] if not x['id'].startswith('EURUSD-L')]; json.dump(J,open(P,'w'),ensure_ascii=False)
print(len(L),cnt,len(J['look'])); print(L[0]['pts'][:4])
