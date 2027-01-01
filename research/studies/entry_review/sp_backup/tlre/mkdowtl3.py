"""12/25 user: a line drawn on H4 Dow points is an H4 line. Lines are built straight from each TF's own Dow pivots.
# 1/1 YR=2023-10:2024-01 env: only this window (quick checks; unset = all, as before)
When a pivot b is confirmed (known), pair it with an earlier pivot a of the same kind (lows: a lower, rising line; highs: a higher,
falling line). Take the earliest a in the look window whose line a-b keeps every candle between: wicks may poke out up to TOLW x ATR,
bodies never (the user's way: 1st and 3rd point; if the 2nd breaks a lot, 2nd and 3rd). Kind: ptl if the line runs with that TF's Dow
trend at the time, else ctl. A line is on show from b's known time until the next line of the same direction (at most LIFE), or GRACE
after a whole body closes beyond it. argv: TOLW out_prefix"""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
SYM=__import__('os').environ.get('SYM','EURUSD')   # 12/30 通貨（初期 EURUSD）
from rvlib import server_to_jst_min
TOLW,OUT=float(sys.argv[1]),sys.argv[2]
ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else ['M15','H1','H4','D1']
SAMEA=int(sys.argv[4]) if len(sys.argv)>4 else 0
NEAR=float(sys.argv[5]) if len(sys.argv)>5 else 99   # 12/25 #10: skip to a later 1st point if a pivot between lies more than NEAR x ATR inside the line
TCH=float(sys.argv[6]) if len(sys.argv)>6 else -1    # 12/25 #15: a new pivot within TCH x ATR of a line still on show is a touch of it: no new line
OUTW=float(sys.argv[7]) if len(sys.argv)>7 else -1   # 12/25 #8: a line broken by a sideways correction while the trend goes on is redrawn a little outside (from its 1st point through the correction's low), if it moves by at most OUTW x ATR
PICK=int(sys.argv[8]) if len(sys.argv)>8 else 0      # 12/25 #3/#4: among the 1st points that pass, take the line most pivots touch (0: the oldest)
TIE=float(sys.argv[9]) if len(sys.argv)>9 else 0.02   # 12/25 round 2 (#2 #4 #5): the outermost point wins unless another is within TIE of the same slope (then the earlier one)
NODOW=int(sys.argv[11]) if len(sys.argv)>11 else 0   # 12/25 round 2 (#2 #4 #5): if the correction has a Dow point of the same kind, the normal rule already draws through it: no redraw
MIDALL=int(sys.argv[12]) if len(sys.argv)>12 else 0   # 12/25 spot check #5 #7 #8 #9: the NEAR check covers every same-kind Dow point between the 2 points (it skipped the ones outside b's level)
SPANK=float(sys.argv[13]) if len(sys.argv)>13 else 0   # 12/25 spot check #6: a line with close points works only near them: shown at most SPANK x (bars between the points) after it is drawn
PT2=float(sys.argv[14]) if len(sys.argv)>14 else 0   # 12/25 point check: the 2nd point = the outermost bar of that pullback seen from the 1st point (bars from 3 before the Dow point until the line is drawn), at most PT2 x ATR outside the Dow point's line
NOSAMEA=int(sys.argv[15]) if len(sys.argv)>15 else 0   # 12/25 point check: once a line broke, no new line from the same 1st point until the trend makes a new high beyond that leg (then the outward redraw takes over)
FAILHI=int(sys.argv[16]) if len(sys.argv)>16 else 0   # 12/25 user: a line with the trend is not needed while the trend runs. It is drawn when the trend fails to make a new high (low): then from the lows (highs) up to the low (high) before the failed high — the lower (upper) side of a triangle
CONFDRAW=int(sys.argv[17]) if len(sys.argv)>17 else 0   # 12/27 user (13-05-07: 「急な線の引き方が悪い。しっかり安値更新してからじゃないと引かない形に」→「それを反映させて、もう一回全部見直そう」):
# a line is drawn only once a close of this TF goes beyond the highest high (buy line; sell: lowest low) between its two points. Until then it does not exist
# (it does not end the older line from the same 1st point, it is not a 'newer line', a new pivot cannot 'touch' it). Never confirmed before its body break or its life: not drawn.
KEEPOLD=int(sys.argv[10]) if len(sys.argv)>10 else 0  # 12/25 round 2 (#7): no redraw while an older line of the same direction (another 1st point) still holds the correction
_E=__import__('os').environ; AFTBR=_E.get('AFTBR')=='1'; BODYTOL=float(_E.get('BODYTOL','0.02'))   # 1/1 案①: after a line of this slope broke, no new one until the pullback passes its high before the break / 案③: body may cross the line by this many ATR (0.02 = as before)
NEWEST=[t for t in __import__('os').environ.get('NEWEST','').split(',') if t]   # 1/1 A2 (user AUDJPY 2023-12-13・EURUSD 2005-04-07: 「割れても押しが続いたら、戻った所の安値で引いて、そこのブレイクを待つ」): try the newest 1st point first on these TFs
FLAT=0.3                                                                                     # 12/25 #10: nearly flat lines are no use (ATR per 10 bars)   # 12/25: 1 = a newer line ends an older one only when it is a redraw from the same 1st point
P={'M15':('15min',15,2*1440,180,4*1440),'H1':('1h',60,7*1440,720,10*1440),'H4':('4h',240,40*1440,2*1440,40*1440),'D1':('1D',1440,200*1440,7*1440,200*1440)}
m=pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); _YR=__import__('os').environ.get('YR'); m=m[_YR.split(':')[0]:_YR.split(':')[1]] if _YR else m; res={'ptl':{},'ctl':{}}
for tf,(rule,bar,look,grace,life) in P.items():
    if tf not in ONLY: continue
    Y=m.resample(rule).agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1' and not __import__('os').environ.get('WKND'): Y=Y[Y.index.dayofweek<5]   # 12/31 WKND=1 keeps weekend days
    J=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); o,h,l,c=(Y[k].values for k in 'ohlc')
    pc=np.r_[c[0],c[:-1]]; A=pd.Series(np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))).ewm(alpha=1/14).mean().values
    D=json.load(open(f'{SP}/review/data/dow_{SYM}_{tf}.json')); piv=sorted([r for r in D['piv'] if r[4] and (not _YR or r[2]>=J[0]+3*bar)],key=lambda r:r[4])
    ST=np.array([r[0] for r in D['st']]); TR=np.array([r[1] for r in D['st']])
    lines=[]; seen=[]; best=None
    trend=lambda t:(int(TR[np.searchsorted(ST,t,'right')-1]) if np.searchsorted(ST,t,'right')>0 else 0)
    EV=[]; lastk={1:None,-1:None}
    LOW={'H1':'M15','H4':'H1','D1':'H4'}
    if FAILHI==2 and tf in LOW:                                   # 12/25: the failed high is seen on the timeframe below (a smaller pullback counts)
        for r in piv: EV.append((r,r[4],'n'))
        lp=sorted([z for z in json.load(open(f'{SP}/review/data/dow_{SYM}_{LOW[tf]}.json'))['piv'] if z[4]],key=lambda z:z[4]); lk={1:None,-1:None}; used=set()
        for r in lp:
            pr=lk[r[1]]
            if pr is not None and (r[3]<pr[3] if r[1]>0 else r[3]>pr[3]):
                opp=[z for z in piv if z[1]==-r[1] and z[4]<=r[4] and z[2]<r[2]]
                if opp:
                    z=max(opp,key=lambda z:z[2])
                    if z[2] not in used: used.add(z[2]); EV.append((z,r[4],'f'))
            lk[r[1]]=r
        EV.sort(key=lambda e:e[1])
    for r in (piv if not (FAILHI==2 and tf in LOW) else []):
        EV.append((r,r[4],'n'))
        if FAILHI:
            pr=lastk[r[1]]
            if pr is not None and (r[3]<pr[3] if r[1]>0 else r[3]>pr[3]):          # a high below the last high (a low above the last low): the trend failed
                opp=[z for z in piv if z[1]==-r[1] and z[4]<=r[4] and (pr[2]<z[2]<r[2])]
                if opp: EV.append((max(opp,key=lambda z:z[2]),r[4],'f'))
        lastk[r[1]]=r
    OUTMAX=float(__import__('os').environ.get('CDOUT','2.0'))   # 12/27: 1 ATR missed 4 of the user's redraws (a sideways pullback after a steep 2nd point), 2 ATR gets them
    def confirm2(L):   # 12/27 CONFDRAW=2 (user's 15 redraws: same 1st point, 2nd point = the outer low that broke the line before it was drawn):
        # walk bar by bar from the 2nd point; a bar whose low (buy) goes beyond the line moves the 2nd point out to it (bodies between must stay inside,
        # at most CDOUT x ATR beyond the first line); the line is drawn at the first close beyond the high between the 1st and the current 2nd point
        s_=L[6]; a,b0=L[9],L[10]; b=b0; y=l if s_>0 else -h; yb=np.minimum(o,c) if s_>0 else -np.maximum(o,c); hy=h if s_>0 else -l; cy=c if s_>0 else -c
        sl0=(y[b0]-y[a])/(b0-a); hi=hy[a:b+1].max(); jend=min(len(J),J.searchsorted(L[0]+life,'left'))
        DBG=str(int(J[a])) in __import__('os').environ.get('CDDBG','').split(',')
        for j in range(b+1,jend):
            sl=(y[b]-y[a])/(b-a); ln_=y[a]+sl*(j-a)
            if yb[j]<ln_-0.02*A[j]:                                  # a body beyond the line: move the 2nd point out
                ii=np.arange(b0,j+1); idx=np.arange(a,j+1); k2=None; why='none'
                for c2 in ii[np.argsort((y[ii]-y[a])/(ii-a),kind='stable')]:   # outermost first; the first one every candle up to now agrees with
                    sl2=(y[c2]-y[a])/(c2-a); vv=y[a]+sl2*(idx-a)
                    if (vv-y[idx]).max()<=TOLW*A[j] and (yb[idx]>=vv-0.02*A[j]).all(): k2=int(c2); break
                if k2 is not None:
                    why=('first' if y[k2]<=y[a] else 'far' if (y[a]+sl0*(k2-a))-y[k2]>OUTMAX*A[j] else 'flat' if abs(sl2)*10<FLAT*A[j] else '')
                if DBG: print('CDDBG',J[j],'move to',J[k2] if k2 is not None else 0,why or 'ok')
                if why: return False
                b=k2; hi=hy[a:k2+1].max()
            elif cy[j]>hi and J[j]+bar>=L[0]:
                if DBG: print('CDDBG',J[j],'drawn, 2nd',J[b])
                L[0]=int(J[j])+bar; L[10]=b; L[4]=int(J[b]); L[5]=float(l[b] if s_>0 else h[b]); L[7]=0; L[1]=L[0]+life
                vv=lambda jj: L[3]+(L[5]-L[3])*(jj-a)/(b-a)
                for jj in range(j+1,min(J.searchsorted(L[0]+life),len(J))):
                    if (max(o[jj],c[jj])<vv(jj)) if s_>0 else (min(o[jj],c[jj])>vv(jj)): L[7]=int(J[jj])+bar; L[1]=L[7]+grace; break
                return True
            else: hi=max(hi,hy[j])
        return False
    def confirm(L):   # 12/27 CONFDRAW: move the line's start to the first close beyond the high between its points; False if that never comes in time
        if CONFDRAW>=2: return confirm2(L)
        s_=L[6]; a,b=L[9],L[10]; hi=(h[a:b+1].max() if s_>0 else -l[a:b+1].min()); cy=c if s_>0 else -c
        j1=min(len(J),J.searchsorted(L[7]-bar,'left') if L[7] else J.searchsorted(L[0]+life,'left'))
        w=np.nonzero(cy[b+1:j1]>hi)[0]
        if not len(w): return False
        L[0]=max(L[0],int(J[b+1+w[0]])+bar); return L[0]<L[1] or not L[7]
    for r,kn,mode in EV:
        kind,tb,pb=r[1],r[2],r[3]; b=J.searchsorted(tb,'right')-1
        s=1 if kind<0 else -1                                   # +1 rising support from lows, -1 falling resistance from highs
        if FAILHI and (mode=='n')==(trend(kn)==s):              # with the trend: wait for the failure; the failure event draws only lines with the trend
            if mode=='n': seen.append(r)
            continue
        prev=[q for q in seen if q[1]==kind and tb-look<=q[2]<tb and s*(pb-q[3])>0]
        if mode=='n': seen.append(r)
        y=l if s>0 else -h; yb=np.minimum(o,c) if s>0 else -np.maximum(o,c); jb=J.searchsorted(kn,'left')
        AT=A[jb-1]
        if TCH>=0:
            live=[L for L in lines if L[6]==s and L[0]<=kn and (not L[7] or L[7]>kn) and L[1]>kn]
            if any(abs(L[3]+(L[5]-L[3])*(b-L[9])/(L[10]-L[9])-y[b]*s)<=TCH*AT for L in live): continue
        hy=h if s>0 else -l
        for q in sorted(prev,key=lambda q:q[2],reverse=tf in NEWEST):   # 1/1 NEWEST: newest 1st point first (the two newest Dow points that pass)
            a=J.searchsorted(q[2],'right')-1
            if b-a<3: continue
            if AFTBR:   # only a line whose 1st point is before a break (a new pullback after the break is free)
                brk=[L0 for L0 in lines if L0[6]==s and L0[7] and q[2]<L0[7]<=kn and J[J.searchsorted(L0[7]-bar,'left')]<tb]
                if brk:
                    L0=max(brk,key=lambda L0:L0[7]); jbr=J.searchsorted(L0[7]-bar,'left')
                    if hy[jbr:jb+1].max(initial=-1e9)<=hy[L0[9]:jbr+1].max(): continue
            if NOSAMEA:
                bad=False
                for L0 in lines:
                    if L0[2]==q[2] and L0[6]==s and L0[7] and L0[7]<=kn:
                        jbr=J.searchsorted(L0[7]-bar,'left')
                        if J[jbr]>=tb: continue                          # the break is the bar that made this pivot (or later): not a redraw after a break
                        if hy[jbr:jb+1].max(initial=-1e9)<=hy[a:jbr+1].max():
                            a0,b0=L0[9],L0[10]; tch=0; last=-9                 # the broken line had NOSAMEA touches or more: it was the line, its break starts a correction
                            for j0 in range(a0,jbr):
                                if abs(y[j0]-(y[a0]+(y[b0]-y[a0])*(j0-a0)/(b0-a0)))<=0.25*A[j0] and j0-last>3: tch+=1; last=j0
                            if tch>=NOSAMEA: bad=True; break
                if bad: continue
            if abs(y[b]-y[a])/(b-a)*10<FLAT*AT: continue
            idx=np.arange(a,b+1); v=y[a]+(y[b]-y[a])*(idx-a)/(b-a)
            if not ((v-y[idx]).max()<=TOLW*AT and (yb[idx]>=v-BODYTOL*AT).all()): continue
            mids=[J.searchsorted(z[2],'right')-1 for z in prev if q[2]<z[2]<tb]
            if any(y[i]-(y[a]+(y[b]-y[a])*(i-a)/(b-a))>NEAR*AT for i in mids): continue
            if MIDALL:                                       # every same-kind Dow point between: at most MIDALL-1 may sit far (NEAR) inside the line
                allm=[J.searchsorted(z[2],'right')-1 for z in seen if z[1]==kind and q[2]<z[2]<tb]
                if sum(1 for i in allm if y[i]-(y[a]+(y[b]-y[a])*(i-a)/(b-a))>NEAR*AT)>=MIDALL: continue
            if not PICK: ta=q[2]; pa=q[3]; break
            tch=sum(1 for z in prev if q[2]<z[2]<tb and abs(y[J.searchsorted(z[2],'right')-1]-(y[a]+(y[b]-y[a])*(J.searchsorted(z[2],'right')-1-a)/(b-a)))<=0.25*AT)
            if 'best' not in dir() or best is None or tch>best[0]: best=(tch,q)
        else:
            if not PICK or best is None: best=None; continue
            q=best[1]; ta=q[2]; pa=q[3]; a=J.searchsorted(q[2],'right')-1; best=None
        if PT2:                                                  # move the 2nd point out to the pullback's outermost bar (known by now)
            sl0=(y[b]-y[a])/(b-a); ii=np.arange(max(a+3,b-3),jb); ii=ii[ii!=b]
            ii=ii[(y[a]+sl0*(ii-a)-y[ii]>0)&(y[a]+sl0*(ii-a)-y[ii]<=PT2*AT)]
            for i2 in ii[np.argsort((y[ii]-y[a])/(ii-a))]:
                idx=np.arange(a,i2+1); v2=y[a]+(y[i2]-y[a])*(idx-a)/(i2-a)
                if (v2-y[idx]).max()<=TOLW*AT and (yb[idx]>=v2-0.02*AT).all(): b=int(i2); tb=int(J[b]); pb=float(l[b] if s>0 else h[b]); break
        k=np.searchsorted(ST,kn,'right')-1; tr=int(TR[k]) if k>=0 else 0
        nm='ptl' if tr==s else 'ctl'
        L=[int(kn),int(kn)+(min(life,int(SPANK*(b-a)*bar)) if SPANK else life),int(ta),float(pa),int(tb),float(pb),s,0,nm,a,b]
        for j in range(jb,min(J.searchsorted(kn+life),len(J))):
            v=pa+(pb-pa)*(j-a)/(b-a)
            if (max(o[j],c[j])<v) if s>0 else (min(o[j],c[j])>v): L[7]=int(J[j])+bar; L[1]=L[7]+grace; break
        if CONFDRAW and nm=='ptl' and not confirm(L): continue   # 推進TL only (the correction lines are left as they are)
        lines.append(L)
    if OUTW>=0:
        add=[]
        for L in lines:
            if not L[7] or L[8]=='x': continue
            s=L[6]; a,b=L[9],L[10]; y=l if s>0 else -h; hy=h if s>0 else -l; yb=np.minimum(o,c) if s>0 else -np.maximum(o,c)
            j=J.searchsorted(L[7]-bar,'left'); top=hy[a:j+1].max();   # 12/25 #7: the trend goes on = a new high above the high before the 2nd point
            kmax=min(len(J),j+int(look/bar/4))
            for k in range(j+1,kmax):
                if y[k]<y[b] - 0*A[k]: break                         # the correction goes past the last Dow low: a real break
                if hy[k]>top:                                        # the trend goes on: redraw outside through the correction's low
                    ii=np.arange(b+3,k+1); ii=ii[(y[a]+(y[b]-y[a])*(ii-a)/(b-a))-y[ii]<=OUTW*A[k]]
                    if len(ii)==0: break
                    sl=(y[ii]-y[a])/(ii-a); mm=int(ii[np.nonzero(sl<=sl.min()+TIE*abs(sl.min()))[0][0]]);   # nearly the same line: take the earlier point   # 12/25 #7: the outermost point seen from the 1st point, so every bar of the correction sits inside the line
                    va=y[a]+(y[b]-y[a])*(mm-a)/(b-a)   # the correction's low: lowest point after the 2nd point (it may poke the line before the body break)
                    if y[mm]<=y[a] or va-y[mm]>OUTW*A[k] or (mm-a)<3 or (mm-b)<3: break   # 12/25: the correction's low must be its own swing, not the bar next to the 2nd point
                    idx=np.arange(a,mm+1); v=y[a]+(y[mm]-y[a])*(idx-a)/(mm-a)
                    if (v-y[idx]).max()>TOLW*A[k] or not (yb[idx]>=v-0.02*A[k]).all(): break
                    if NODOW:                                         # a Dow point of the same kind just after mm (within NODOW bars) and further out: the normal line covers it
                        slm=(y[mm]-y[a])/(mm-a); nd=[J.searchsorted(r[2],'right')-1 for r in piv if r[1]==(-1 if s>0 else 1) and J[mm]<r[2]<=J[min(len(J)-1,mm+NODOW)]]
                        if any((y[n]-y[a])/(n-a)<=slm for n in nd): break
                    if KEEPOLD and any(Lo is not L and Lo[6]==s and Lo[2]!=L[2] and Lo[0]<=J[k] and (not Lo[7] or Lo[7]>J[k]) and Lo[1]>J[k]
                                       and y[mm]>=(Lo[3]+(Lo[5]-Lo[3])*(mm-Lo[9])/(Lo[10]-Lo[9]))*s-0.2*A[k] for Lo in lines): break
                    pm=float(l[mm] if s>0 else h[mm]); kn2=int(J[k])+bar
                    N=[kn2,kn2+life,L[2],L[3],int(J[mm]),pm,s,0,L[8],a,mm]
                    for jj in range(k+1,min(J.searchsorted(kn2+life),len(J))):
                        vv=L[3]+(pm-L[3])*(jj-a)/(mm-a)
                        if (max(o[jj],c[jj])<vv) if s>0 else (min(o[jj],c[jj])>vv): N[7]=int(J[jj])+bar; N[1]=N[7]+grace; break
                    if CONFDRAW and N[8]=='ptl' and not confirm(N): break
                    add.append(N); break
        print(tf,'外側への引き直し',len(add)); lines=sorted(lines+add,key=lambda L:L[0])
    if CONFDRAW: lines.sort(key=lambda L:L[0])
    for i,L in enumerate(lines):                                 # life: until the next line of the same direction, at most LIFE
        nx=[q[0] for q in lines[i+1:i+400] if q[6]==L[6] and q[0]>L[0] and (not SAMEA or q[2]==L[2])]
        end=min([L[0]+(min(life,int(SPANK*(L[10]-L[9])*bar)) if SPANK else life)]+nx[:1]); a,b=L[9],L[10]; s=L[6]
        j0=J.searchsorted(L[0],'left'); j1=J.searchsorted(end,'left')
        for j in range(j0,min(j1,len(J))):
            v=L[3]+(L[5]-L[3])*(j-a)/(b-a)
            if (max(o[j],c[j])<v) if s>0 else (min(o[j],c[j])>v): L[7]=int(J[j])+bar; end=min(end,L[7]+grace); break
        L[1]=int(end)
        res[L[8]].setdefault(tf,[]).append([L[0],L[1],L[2],round(L[3],5),L[4],round(L[5],5),L[6] if L[8]=='ptl' else -L[6],L[7]])
    print(tf,{k:len(v.get(tf,[])) for k,v in res.items()})
for nm in res: json.dump(res[nm],open(f'{OUT}_{nm}.json','w'),separators=(',',':'))
