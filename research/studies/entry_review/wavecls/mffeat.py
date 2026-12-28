# 12/28 (user: 「M15 の形をいくつかチャート候補出して、今回は M15 の形だけ見る。いいやつも悪いやつも、ずれてるやつも、M15 ここで入ったらいいのにみたいなやつも。100 件ぐらい」):
#  for every entry of the standard (results/wide_std), the M15 swings the trigger saw (cand_v7.trig5: zigzag ZZ*ATR4 from 24 h before the touch up to the trigger bar):
#  neck = the last fixed high (buy) before the latest low, hA = the fixed high before it (NECKH: hA above the neck), the pullback bottom, the low before it,
#  dbl (double bottom), far (trigger close above the bottom, ATR4), impx (12 h move into the area, ATR4), lh (neck is a lower high or lows fell). Run inside cand_v7's set-up.
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
out={}
for e in json.load(open('results/wide_std/wide.json')):
    v,t0,te,a4=e['v'],e['t0'],e['te'],e['a4']; i=int(MJ.searchsorted(te)); a=max(0,MJ.searchsorted(t0-24*60))
    P=zigzag(a,i,ZZ*a4); Q=[p for p in P if p[0]==v]
    if not Q: continue
    m,L=Q[-1][1],Q[-1][2]; bot=(Ml if v>0 else Mh)[m+1:i]
    if not len(bot): continue
    b=float(bot.min() if v>0 else bot.max()); bi=int(m+1+(bot.argmin() if v>0 else bot.argmax())); pl=[p for p in P if p[0]==-v and p[1]<m]
    hA=Q[-2] if len(Q)>=2 else None
    k1=MJ.searchsorted(t0-12*60); i0=MJ.searchsorted(t0); s2=(Mh if v>0 else Ml)[k1:i0+1]
    lw=[p for p in P if p[0]==-v and p[1]<m]
    out[f"{te},{v}"]=dict(neck=float(L),tn=int(MJ[m]),hA=float(hA[2]) if hA else None,tA=int(MJ[hA[1]]) if hA else None,
        dA=round(float(v*(hA[2]-L)/a4),2) if hA else None, bot=b, tb=int(MJ[bi]), lA=float(pl[-1][2]) if pl else None, tlA=int(MJ[pl[-1][1]]) if pl else None,
        dbl=bool(bool(pl) and abs(pl[-1][2]-b)<=0.3*a4), far=round(float(v*(Mc[i]-b)/a4),2), impx=round(float(v*((s2.max() if v>0 else s2.min())-b)/a4),2),
        lh=bool(len(Q)>=2 and (v*(Q[-2][2]-L)>0 or (len(lw)>=2 and v*(lw[-2][2]-lw[-1][2])>0))), ns=len(P))
json.dump(out,open('results/wide_std/mf.json','w'),default=lambda o: o.item() if hasattr(o,'item') else bool(o)); print('mf',len(out))
