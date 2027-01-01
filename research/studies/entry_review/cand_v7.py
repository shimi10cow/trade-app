"""v7 (12/25 A1 comments): v6 + the place by H4 wave progress (CHART_READING 6-5..6-8: early in the H4 wave an H1 pullback is fine,
later wait for an H4/D1 place) + lines broken twice are no basis (#5 #6) + no H1 line once the H1 push is broken (H1 Dow against, #2).
env: R1=K (H1 lines only while at most K H4 pullbacks since the wave start; -1 off), R2=1, R3=1"""
import sys,os
R1=int(os.environ.get('R1','-1')); R2=int(os.environ.get('R2','0')); R3=int(os.environ.get('R3','0')); R4=float(os.environ.get('R4','0'))
os.environ['REC']='1'; sys.argv=['x','D1,H4,H1']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v6.py').read().split("yrs=sum((b-a)")[0])
H1J,H1h,H1l,H1c,_=bars('1h',60); _H4J,H4h,H4l,_,_=bars('4h',240); _DJ2,Dh,Dl,Dc,AD=bars('1D',1440); print('D1 same',len(_DJ2)==len(DJ) and bool((_DJ2==DJ).all()),file=sys.stderr)
if os.environ.get('WINS'):   # 12/25: other periods, e.g. WINS=2006:2007,2012:2013 (years, Jan 1 to Jan 1 UTC)
    import calendar as _cal
    WIN=[(w,_cal.timegm((int(w.split(':')[0]),1,1,0,0,0))//60,_cal.timegm((int(w.split(':')[1]),1,1,0,0,0))//60) for w in os.environ['WINS'].split(',')]
# 1/1 A3 TLDIR (user: 「推進か調整かは、その時間足のダウの向きではなく入りの向きで分ける。根本の考え方。旗ではなくルール」「上昇の TL が引けても、売りで入りたいなら推進の扱いではない」):
#  a line is filed by its slope, not by the Dow direction it was drawn in: PT (r[6]==v) = every line sloping v's way (the old PT of v, and the old CT of the
#  opposite Dow: e.g. the rising line under the lows of a rally inside a downtrend is a buy 推進 TL), CT (r[6]==v) = every line sloping against v. Off by default.
TLDIR=int(os.environ.get('TLDIR','0'))
if TLDIR:
    for _tf in list(PT):
        _p,_c=PT[_tf],CT.get(_tf,[])
        PT[_tf]=_p+[r[:6]+[-r[6]]+r[7:] for r in _c]; CT[_tf]=_c+[r[:6]+[-r[6]]+r[7:] for r in _p]
        for _L in (PT[_tf],CT[_tf]): _L.sort(key=lambda r:r[0])
H1DOW=int(os.environ.get('H1DOW','0'))   # 1/1 (user: 「H1 の入りはダウの向きにしよう（H1 のダウが入りの向きの時だけ H1 の線で入る）。H4 はどっちでもいい」): off by default
# 12/25 fix: a line is straight in the bars of its own timeframe (H1 lines were valued on H4 bars)
_TFJ={'M15':MJ,'H1':H1J,'H4':HJ,'D1':DJ}
_TFOF={}
for _tf in PT:
    for _r in PT[_tf]: _TFOF[id(_r)]=_tf
for _tf in CT:
    for _r in CT[_tf]: _TFOF[id(_r)]=_tf
# 12/26 (user: 「実体で越えた丸が全部ずれてる」): a line's points r[2], r[4] are bar START times (as the chart), J are bar END times, so the old lookup
# put both points one bar early: the line read one bar ahead of the chart (a close above a rising line on the chart could count as below it).
# LVFIX=1 values the line as the chart draws it. Off by default (the standard stays as it was until you decide).
LVFIX=int(os.environ.get('LVFIX','0')); _BLM={'M15':15,'H1':60,'H4':240,'D1':1440}
def lv_at(r,t):
    tf_=_TFOF.get(id(r),'H4'); J=_TFJ[tf_]
    if LVFIX: a,b,k=J.searchsorted(r[2]+_BLM[tf_]),J.searchsorted(r[4]+_BLM[tf_]),J.searchsorted(t,'right')-1
    else: a,b,k=J.searchsorted(r[2],'right')-1,J.searchsorted(r[4],'right')-1,J.searchsorted(t,'right')-1
    return r[3]+(r[5]-r[3])*(k-a)/max(1,b-a) if b>a else r[5]
S4=DW['H4']['st']; T4=SK['H4']
def wstart(v,t):
    """the wave start: the later of the view change to v and the H4 Dow turn to v"""
    p=[e for e in EV if e[0]<=t]; tv=None
    for e in p[::-1]:
        if e[1]!=v: break
        tv=e[0]
    k=T4.searchsorted(t,'right')-1; th=None
    while k>0 and S4[k][1]==v: th=S4[k][0]; k-=1
    if int(os.environ.get('STG','1'))==2:
        th=th if th is not None else t
        if int(os.environ.get('WPT','0'))==1 or _WPT_ON[0]:   # 12/25 H4 の波 #7: while an H4 propulsion TL on the v side is unbroken, the wave started at its first point
            o=[r[2] for r in PT['H4'] if r[6]==v and r[0]<=t and r[2]>=t-120*1440 and (not r[7] or r[7]>t)]
            if o: th=min(th,min(o))
        return th
    c=[x for x in (tv,th) if x is not None]; return max(c) if c else t
_WPT_ON=[False]
def npull(v,t):
    t0=wstart(v,t); return sum(1 for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-v and r[4]>t0)
def nbreaks(r,t,tf,v):
    J,C=(H1J,H1c) if tf=='H1' else (HJ,Hc)
    i0,i1=J.searchsorted(r[4],'right'),J.searchsorted(t,'right'); n=0; out=False
    for i in range(i0,i1):
        lv=lv_at(r,int(J[i])); a=A4[HJ.searchsorted(int(J[i]),'right')-1]
        b=v*(C[i]-lv)<-0.05*a
        if b and not out: n+=1
        out=b
    return n
BR=int(os.environ.get('BR','0'))
# 12/26 (wide population): BR also turns on the 出入口・2回止まった places. BRF=0 keeps those places but drops BR's two filters:
# the 伸び切り wait (BRF) and H1 TL only at the H4 beginning (H1S). Both default on, so BR=1 alone is unchanged.
BRF=int(os.environ.get('BRF','1')); H1S=int(os.environ.get('H1S','1'))
def stage(v,t):
    n=npull(v,t); return '初め' if n<=int(os.environ.get('STGN','2')) else ('伸び切り' if n>=4 else '進んだ')   # 12/25 2010: good answers all at pull 0-1
def door(v,t):
    """出入口 (DISCRETIONARY_RULES 14, CHART_READING 4-3): when H4 turned to v, the last H4 high (buy) broken by that turn.
    Valid for 30 days, until an H4 close goes back through it, and for at most 2 returns to it."""
    k=T4.searchsorted(t,'right')-1
    if k<1 or S4[k][1]!=v: return []
    while k>0 and S4[k-1][1]==v: k-=1
    tt=S4[k][0]
    if t-tt>float(os.environ.get('DOORDAYS','30'))*1440: return []   # 12/28 DOORDAYS (user: 「出入口と前の高値は 10 日、それでいい」): days from the H4 turn
    H=[r for r in P4[:PK['H4'].searchsorted(tt,'right')] if r[1]==v and r[2]<tt]
    if not H: return []
    p=H[-1][3]; j0=HJ.searchsorted(tt); j=HJ.searchsorted(t,'right')-1; a=A4[j]
    if os.environ.get('DOORTOL'):   # 12/25 #3: count returns from the first H4 close beyond it, as 前の高値 does
        br=[k for k in range(HJ.searchsorted(H[-1][2],'right'),j+1) if v*(Hc[k]-p)>0]
        if not br: return []
        j0=br[0]
    if (v*(Hc[j0:j+1]-p)<-float(os.environ.get('DOORTOL','0'))*a).any(): return []   # 12/25 #3: same return tolerance as 前の高値
    near=v*((Hl if v>0 else Hh)[j0:j+1]-p)<=0.3*a; rets=int(((near[1:])&(~near[:-1])).sum())
    if rets<=2: GEV[('出入口',round(float(p),5))]=dict(ev=int(tt),hi=int(H[-1][2]))
    return [(float(p),'出入口')] if rets<=2 else []
def twice(v,t):
    """a level that stopped price twice (CHART_READING 4-1, 7-21): two or more H4 lows (buy) within 0.3 ATR4 in 120 days, not closed through since"""
    j=HJ.searchsorted(t,'right')-1; a=A4[j]
    L=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-v and r[2]>=t-120*1440]
    TW=int(os.environ.get('TWICE','1'))
    if TW==0: return []
    if TW==4:   # 12/25 (user): two stops inside the current H4 trend or the one before it, and the level never clearly crossed (H4 close beyond by TWX ATR4) from the first stop to now
        k=T4.searchsorted(t,'right')-1
        if k<0: return []
        for _ in range(2):
            d=S4[k][1]
            while k>0 and S4[k-1][1]==d: k-=1
            if _==0 and k>0: k-=1
        st=S4[k][3] or S4[k][0]; TWX=float(os.environ.get('TWX','0.3'))
        L=[r for r in L if r[2]>=st]; out=[]
        for x in range(len(L)):
            for y in range(x+1,len(L)):
                if abs(L[x][3]-L[y][3])<=0.3*a:
                    p=(L[x][3]+L[y][3])/2; k0=HJ.searchsorted(L[x][2],'right')
                    if not (v*(Hc[k0:j+1]-p)<-TWX*a).any() and all(abs(p-q)>0.3*a for q,_ in out): out.append((float(p),'2回止まった')); GEV[('2回止まった',round(float(p),5))]=dict(ev=int(L[y][2]),first=int(L[x][2]))
        return out
    if TW==3:   # the stops inside the current H4 trend, whichever way it goes (a double top at the end of an up trend counts for a sell)
        k=T4.searchsorted(t,'right')-1
        if k<0: return []
        d=S4[k][1]
        while k>0 and S4[k-1][1]==d: k-=1
        L=[r for r in L if r[2]>=(S4[k][3] or S4[k][0])]
    if TW==2:   # 12/25 抜き打ち 2 #5・#8: only two stops inside the current H4 trend on the v side (since its H4 Dow turn), not any two lows in 120 days
        k=T4.searchsorted(t,'right')-1
        if k<0 or S4[k][1]!=v: return []
        while k>0 and S4[k-1][1]==v: k-=1
        L=[r for r in L if r[2]>=S4[k][0]-0*1440 or r[2]>=S4[k][3] if S4[k][3] is not None] if False else [r for r in L if r[2]>=(S4[k][3] or S4[k][0])]
    out=[]
    for x in range(len(L)):
        for y in range(x+1,len(L)):
            if abs(L[x][3]-L[y][3])<=0.3*a:
                p=(L[x][3]+L[y][3])/2; k0=HJ.searchsorted(L[y][2],'right')
                _xc=int((np.diff(np.sign(Hc[max(0,j-180):j-2]-p))!=0).sum()) if HZX else 0   # 12/25 viewopp #6・#7: a level crossed many times (H4 closes, 30 days) is not working
                if not (v*(Hc[k0:j+1]-p)<-0.3*a).any() and all(abs(p-q)>0.3*a for q,_ in out) and not (HZX and _xc>=HZX): out.append((float(p),'2回止まった'))
    return out
def h4ct_broken(v,t0,te):
    return any((r[5]-r[3])*v<0 and r[2]>=t0-5*1440 and r[7] and r[7]<=te for r in CT['H4'])
FX=int(os.environ.get('FX','0')); TRG2=int(os.environ.get('TRG2','0')); HBR=float(os.environ.get('HBR','0.15')); M15C=int(os.environ.get('M15C','0'))
_CONF={}
def tl_conf(r,v):
    """12/25 #3-5: a propulsion TL counts only after price makes a new high (buy) beyond the highest high between its two points"""
    key=(r[2],r[4],v)
    if key not in _CONF:
        i0,i1=MJ.searchsorted(r[2]),MJ.searchsorted(r[4],'right')
        if v>0: hi=Mh[i0:i1].max(); w=np.nonzero(Mc[i1:]>hi)[0]
        else: hi=Ml[i0:i1].min(); w=np.nonzero(Mc[i1:]<hi)[0]
        _CONF[key]=int(MJ[i1+w[0]]) if len(w) else 10**12
        if CONFTF:   # 12/27 (user: 「高値更新したらその点で引いていいとしてるけど、実体ベースで少なくとも抜けてこないときつい。そこからレンジを組むパターンもある。
            # 実体ベースである程度抜けてくるのが大事」): the close of the line's own TF must go beyond that high by CM ATR4 (M15 closes no longer count)
            tf_=_TFOF.get(id(r),'H4'); J,Cc={'H1':(H1J,H1c),'H4':(HJ,Hc),'D1':(DJ,Dc),'M15':(MJ,Mc)}[tf_]
            k0=J.searchsorted(r[4]+_BLM[tf_])+1; ok=10**12
            for k in range(k0,len(J)):
                if v*(Cc[k]-hi)>CM*A4[HJ.searchsorted(int(J[k]),'right')-1]: ok=int(J[k]); break
            if CONFLO:   # 12/27 (user: 「一つ下の時間足の終値が超えてるんやったら、ヒゲで戻ってきたとしても、そのトレンドラインは効いたことにしよう」 案4):
                # a close of the next lower TF beyond that high (by CM ATR4) also confirms the line; the earlier of the two counts
                lo={'H1':(MJ,Mc),'H4':(H1J,H1c),'D1':(HJ,Hc)}.get(tf_)
                if lo:
                    LJ,LC=lo; j0=LJ.searchsorted(r[4]+_BLM[tf_],'right'); jj=np.arange(j0,len(LJ))
                    a4l=A4[np.clip(HJ.searchsorted(LJ[j0:],'right')-1,0,len(A4)-1)]
                    w=np.nonzero(v*(LC[j0:]-hi)>CM*a4l)[0]
                    if len(w): ok=min(ok,int(LJ[j0+w[0]]))
            _CONF[key]=ok
    return _CONF[key]
CONFTF=int(os.environ.get('CONFTF','0')); CM=float(os.environ.get('CM','0')); TLAGE=float(os.environ.get('TLAGE','0')); TLRUN=float(os.environ.get('TLRUN','0')); TLAWAY=float(os.environ.get('TLAWAY','0')); CONFLO=int(os.environ.get('CONFLO','0')); TLAFTER=int(os.environ.get('TLAFTER','0'))
TOUCHH=float(os.environ.get('TOUCHH','48')); DBSHAPE=int(os.environ.get('DBSHAPE','0')); GEV={}   # 12/28 EV: (kind, price) -> the line's event, filled by the ground functions (record only)
DBN=int(os.environ.get('DBN','0')); DBREV=int(os.environ.get('DBREV','0')); DBDAYS=float(os.environ.get('DBDAYS','30'))
def dbneck(v,t):
    """12/27 the neck of an H4 double bottom (buy; top for sell), exactly as mt5_ea/live/eas/dsc.py's W scene (user: 「前に決めたやつでやれ」):
    two consecutive H4 lows 6..60 H4 bars apart, the 2nd 0..0.5 ATR above the 1st (切り上げ), the neck = the highest H4 high between them,
    >= 1 ATR above the higher low and < 6 ATR above the lower low; the move before = from the highest H4 high in the 60 bars before the 1st low
    down to the lower low, 4..8 ATR; born at the first H4 close beyond the neck within 30 bars of the 2nd low (before any close below the lower low);
    alive 30 days and until an H4 close goes back through it by 0.3 ATR4. DBN=2 adds (user: 「トレンド転換のところで発生してる条件。トレンドの中で
    できてるやつはボトムではない」): the H4 Dow was against the entry at the 1st low."""
    if not DBN: return []
    j=HJ.searchsorted(t,'right')-1
    if j<2: return []
    P=P4[:PK['H4'].searchsorted(t,'right')]
    Lo=[r for r in P if r[1]==-v and r[2]>=t-120*1440]; out=[]
    hh,ll=(Hh,Hl) if v>0 else (-Hl,-Hh)            # mirror for sell: work in "buy" terms
    for y in range(len(Lo)-1,0,-1):
        a_,b=Lo[y-1],Lo[y]; ka,kb=HJ.searchsorted(a_[2]),HJ.searchsorted(b[2])
        if not 6<=kb-ka<=60: continue
        A=A4[min(kb,len(A4)-1)]; p1,p2=v*a_[3],v*b[3]
        d2=(p2-p1)/A; lc=Hc if v>0 else -Hc   # DBN=3 (12/27 user: 「データ見て幅決めたい」): 2nd low up to 1.5 ATR above, or below the 1st by a wick only
        if DBN>=3:                              #  (no H4 close below the 1st low from it to the 2nd), the move before >= 4 ATR with no upper limit;
            if d2>1.5 or (d2<0 and (lc[ka:kb+1]<p1).any()): continue   #  the kind carries the numbers (r = move before, d = 2nd - 1st, ATR)
        elif not 0<=d2<=0.5: continue
        neck=hh[ka:kb+1].max(); ext=min(p1,p2)
        if DBSHAPE and (kb-ka<8 or int((hh[ka:kb+1]>=neck-0.3*A).sum())<2): continue   # 12/28 DBSHAPE (user: 「1、2 両方とも入れちゃっていい」): 谷の間 >= 8 H4 bars, the neck made by >= 2 H4 bars within 0.3 ATR
        if neck-max(p1,p2)<A or neck-ext>=6*A: continue
        k0=max(0,ka-60); rise=(hh[k0:ka+1].max()-ext)/A
        if rise<4 or (DBN<3 and rise>=8): continue
        if DBN>=2 and S4[T4.searchsorted(a_[2],'right')-1][1]!=-v: continue
        if DBREV:   # 12/27 (user: 「ネックはもう逆に転換したら一旦使わないでいい」): not once the H4 Dow, after turning to v, has turned back against v
            _st=[S4[k][1] for k in range(T4.searchsorted(a_[2],'right')-1,T4.searchsorted(t,'right'))]
            if v in _st and -v in _st[_st.index(v):]: continue
        born=None
        for k in range(kb+1,min(kb+31,j+1)):
            if v*Hc[k]<ext: break
            if v*Hc[k]>neck: born=k; break
        if born is None or t-HJ[born]>DBDAYS*1440: continue   # 12/27 DBDAYS (default 30): days the neck can be used after the break
        nk=v*neck
        if (v*(Hc[born:j+1]-nk)<-0.3*A4[j]).any(): continue
        if all(abs(nk-q)>0.3*A4[j] for q,_ in out):   # 12/28: the kind keeps its plain name; the W numbers go to EV (record)
            out.append((float(nk),'ダブルボトムのネック')); GEV[('ダブルボトムのネック',round(float(nk),5))]=dict(ev=int(HJ[born]),t1=int(a_[2]),t2=int(b[2]),rise=round(float(rise),2),d2=round(float(d2),2),w=int(kb-ka))
    return out
def grounds(v,t,x,a4):
    """the grounds touched at t (within 0.3 ATR4 of the pullback extreme x), each with what is needed to check it later"""
    out=[]
    for p,k in (hz_new(v,t) if HZ==2 else hz_old(v,t))+(door(v,t)+twice(v,t) if BR else [])+dbneck(v,t):
        if -0.3*a4<=v*(x-p)<=0.3*a4: out.append(('hz',k,p,None))
    sg=stage(v,t) if BR else None
    for tf in AREA:
        if tf=='H1' and BR and H1S and sg!='初め': continue
        if tf=='H1' and H1DOW and h1tr(t)!=v: continue
        for r in PT[tf]:
            if r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t) and -0.3*a4<=v*(x-lv_at(r,t))<=0.3*a4:
                if R2 and nbreaks(r,t,tf,v)>=2: continue
                if FX>=2 and tl_conf(r,v)>(t-4*15 if TLAFTER else t): continue   # 12/27 TLAFTER (user: 「確定しました。その後、確定した線にぶつかって抵抗を受けて、M15 が出たらエントリー」): the 4 M15 bars of the touch all after the confirmation
                if TLAGE>0:   # 12/27 L1 (user: 「トレンドが走った後の古い線は使わない」; 三角保ち合いの線・近い2点の線を後で使う): age = bars from the 2nd point to now / bars between the points
                    J_=_TFJ[tf]; ia,ib,it=J_.searchsorted(r[2]),J_.searchsorted(r[4]),J_.searchsorted(t,'right')-1
                    if (it-ib)/max(1,ib-ia)>TLAGE: continue
                if TLRUN>0:   # 12/27 走り倍率 (user: 「トレンドが走って、そこから戻ってきたところで使うのは、そのトレンドを見てるわけじゃないからダメ」; WM1 9/11 使わない):
                    # (best price after the 2nd point until now − the 2nd point) ÷ (best price between the points − the 1st point), on the line's TF bars; above TLRUN: no ground
                    tfb={'H1':(H1J,H1h,H1l),'H4':(_H4J,H4h,H4l),'D1':(_DJ2,Dh,Dl)}.get(tf)
                    if tfb:
                        J_,hh,ll=tfb; ia,ib,it=J_.searchsorted(r[2]),J_.searchsorted(r[4]),J_.searchsorted(t,'right')-1
                        hy=hh if v>0 else -ll
                        if it>ib:
                            leg=hy[ia:ib+1].max()-v*r[3]; run=hy[ib:it].max()-v*r[5]
                            if leg>0 and run/leg>TLRUN: continue
                if TLAWAY>0:   # 12/27 WH7 (user: 「TL が効いているとは、TL が引けた後に反発すること」18-11-16・23-05-17): after the line is drawn (r[0]) and before
                    # this touch, a bar of the line's TF must have gone TLAWAY ATR4 away from the line on the entry side; a touch on the very pullback that made the 2nd point is no ground
                    tfb={'H1':(H1J,H1h,H1l),'H4':(_H4J,H4h,H4l),'D1':(_DJ2,Dh,Dl)}.get(tf)
                    if tfb:
                        J_,hh,ll=tfb; k0,k1=J_.searchsorted(r[0],'right'),J_.searchsorted(t-4*15,'right')   # bars that ended after the line appeared, before the 4 M15 bars of this touch
                        if k1<=k0: continue
                        ia,ib=J_.searchsorted(r[2]+_BLM[tf]),J_.searchsorted(r[4]+_BLM[tf]); kk=np.arange(k0,k1)
                        lvk=r[3]+(r[5]-r[3])*(kk-ia)/max(1,ib-ia) if ib>ia else np.full(len(kk),r[5])
                        dep=(hh[k0:k1]-lvk) if v>0 else (lvk-ll[k0:k1])
                        if not (dep>=TLAWAY*a4).any(): continue
                out.append(('tl','推進TL '+tf,None,r))
    return out
def alive_at(g,v,t0,te):
    """12/25 #2 #9 #10: the ground must still hold when you enter: a TL not broken by te, a level with no H4 close through it"""
    if g[0]=='tl': return not g[3][7] or g[3][7]>te
    j0,j1=HJ.searchsorted(t0,'right'),HJ.searchsorted(te,'right')
    if FX>=3:
        k0,k1=H1J.searchsorted(t0-60,'right'),H1J.searchsorted(te-60,'right')     # H1 bars closed between the touch and the entry
        if (v*(H1c[k0:k1]-g[2])<-HBR*A4[HJ.searchsorted(te,'right')-1]).any(): return False
    return not (v*(Hc[j0:j1]-g[2])<0).any()
HZ=int(os.environ.get('HZ','1'))
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/hz2.py').read())
def base(v,t):
    L=list(hz_new(v,t) if HZ==2 else hz_old(v,t))
    if BR: L+=door(v,t)+twice(v,t)
    L+=dbneck(v,t)
    early=None
    for tf in AREA:
        for r in PT[tf]:
            if not(r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t)): continue
            if tf=='H1':
                if R3 and h1tr(t)==-v: continue
                if R1>=0:
                    if early is None: early=npull(v,t)<=R1
                    if not early: continue
            if R2 and nbreaks(r,t,tf,v)>=2: continue
            L.append((lv_at(r,t),'推進TL '+tf))
    if BR:
        sg=stage(v,t); L=[x for x in L if not (H1S and x[1]=='推進TL H1' and sg!='初め')]
        return L
    if R4:
        n=npull(v,t); big=[x for x in L if x[1] in ('推進TL H4','推進TL D1')]; h1=[x for x in L if x[1]=='推進TL H1']; oth=[x for x in L if not x[1].startswith('推進TL')]
        if n<=1: L=oth+h1+([] if R4>=2 else big)
        else: L=oth+big
    return L
TRIG=int(os.environ.get('TRIG','3'))
def trig4(v,t0,tmax,lv,a4):
    """12/25 (your words): the M15 correction TL of this pullback breaks first, then the M15 Dow turns: a close beyond the M15 戻り高値
    (the last M15 high of the pullback), or beyond the neck of an M15 double bottom (two lows within 0.3 ATR4, the high between them)."""
    i0,i1=MJ.searchsorted(t0,'right'),MJ.searchsorted(tmax,'right')
    C=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[2]>=t0-2*1440 and r[7] and t0-4*60<r[7]<=tmax]
    tlb=min((r[7] for r in C),default=None)
    has=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[2]>=t0-2*1440 and r[0]<=tmax]
    for i in range(i0,i1):
        t=int(MJ[i])
        if v*((Ml if v>0 else Mh)[i]-lv)<-1.0*a4: return (t,'失敗')
        if TRIG==4 and (tlb is None or t<tlb): continue
        if TRIG==6 and any(r[0]<=t and not (r[7] and r[7]<=t) for r in has) and (tlb is None or t<tlb): continue
        P=[r for r in PM[:PMK.searchsorted(t,'right')] if r[2]>=t0-12*60]
        hs=[r for r in P if r[1]==v]
        if not hs: continue
        r=hs[-1]; k=MJ.searchsorted(r[2]+15)
        if k>=i: continue
        if TRG2==1:   # tried 12/25: break only a lower 戻り高値 / higher 押し安値 — too strict (入る 20 -> 6), not used
            prev=[q for q in PM[:PMK.searchsorted(r[2],'right')] if q[1]==v and q[2]<r[2]]
            if prev and v*(r[3]-prev[-1][3])>0: continue
        if TRG2==2 and (v*(Mc[k:i]-r[3])>float(os.environ.get('TRG2W','0'))*a4).any(): continue   # 12/25 2010 #12-14: the point was already closed through — crossing it again is just a new low, not a turn
        mg=float(os.environ.get('TMG','0'))*a4      # 12/25 #6: the close must clear the high, not just touch it
        if v*Mc[i]>v*r[3]+mg and v*Mc[i-1]<=v*r[3]+mg:
            lows=[q for q in P if q[1]==-v and q[2]<r[2]]; after=(Ml if v>0 else Mh)[k:i]
            dip=abs(r[3]-(after.min() if v>0 else after.max()))
            db=bool(lows) and abs((after.min() if v>0 else after.max())-lows[-1][3])<=0.3*a4
            tl='TL抜け→' if tlb is not None and tlb<=t else ''
            if dip>=PROM*a4: return (t,f'M15 {tl}ダウ転換')
            if db and dip>=float(os.environ.get('DBP','0'))*a4: return (t,f'M15 {tl}ダブルボトム')
    return None
if TRIG in (4,5,6): trig=trig4
# 12/26 (user: M15 のダウを波の数えと揃えるか): ZZM>0 = the trigger's M15 swing size is ZZM x the M15 ATR7 (Wilder) at each bar, like the
# wave counts' Dow (1.9 x ATR7 of that TF), instead of ZZ x ATR4. Off by default. The other trigger sizes (PROM, DBP, TMG) stay in ATR4.
ZZM=float(os.environ.get('ZZM','0'))
# 12/29 LINESW=1 (user: 「TL と両方は 0.5 今で、水平線は 2.2 のイメージ」): per touch, a line with any TL → M15 0.5 ATR4 + 今 (ZZM=0, TRIGBOT=0); horizontal lines only → 2.2 ATR7 + イメージ (ZZM=2.2, TRIGBOT=2). Off by default.
LINESW=int(os.environ.get('LINESW','0'))
if ZZM or LINESW:
    _pc=np.r_[Mc[0],Mc[:-1]]; _tr=np.maximum(Mh-Ml,np.maximum(np.abs(Mh-_pc),np.abs(Ml-_pc)))
    AM=np.empty_like(_tr); AM[0]=_tr[0]
    for _k in range(1,len(_tr)): AM[_k]=AM[_k-1]+(_tr[_k]-AM[_k-1])/7
def zigzag_m(a,b):
    P=[]; d=0; eh=Mh[a]; el=Ml[a]; hi_i=a; lo_i=a
    for k in range(a+1,b):
        zz=ZZM*AM[k]
        if d>=0 and Mh[k]>=eh: eh,hi_i=Mh[k],k
        if d<=0 and Ml[k]<=el: el,lo_i=Ml[k],k
        if d>=0 and eh-Ml[k]>=zz and hi_i<k or (d==0 and eh-Ml[k]>=zz):
            P.append((1,hi_i,eh)); d=-1; el,lo_i=Ml[k],k
        elif d<=0 and Mh[k]-el>=zz and lo_i<k or (d==0 and Mh[k]-el>=zz):
            P.append((-1,lo_i,el)); d=1; eh,hi_i=Mh[k],k
    return P
def zigzag(a,b,zz):
    """M15 swings from bar a to bar b-1 (bars up to now only): a swing is fixed once price moves zz the other way. Returns [(kind,index,price)], kind 1 = high, -1 = low; the last one is still open."""
    P=[]; d=0; ei=a; eh=Mh[a]; el=Ml[a]; hi_i=a; lo_i=a
    for k in range(a+1,b):
        if d>=0 and Mh[k]>=eh: eh,hi_i=Mh[k],k
        if d<=0 and Ml[k]<=el: el,lo_i=Ml[k],k
        if d>=0 and eh-Ml[k]>=zz and hi_i<k or (d==0 and eh-Ml[k]>=zz):
            P.append((1,hi_i,eh)); d=-1; el,lo_i=Ml[k],k
        elif d<=0 and Mh[k]-el>=zz and lo_i<k or (d==0 and Mh[k]-el>=zz):
            P.append((-1,lo_i,el)); d=1; eh,hi_i=Mh[k],k
    return P
def _run4(v,t):
    k=T4.searchsorted(t,'right')-1
    if S4[k][1]!=v: return 0.0
    while k>0 and S4[k-1][1]==v: k-=1
    return v*(Mc[MJ.searchsorted(t,'right')-1]-S4[k][2])/A4[HJ.searchsorted(t,'right')-1]
_ORIG={}
def trig5(v,t0,tmax,lv,a4):
    """12/25 (2010 answers): M15 Dow turn read from bars up to now only (no late pivots).
    Buy: in the M15 zigzag (ZZ*ATR4) since 24 h before the touch, the 戻り高値 is the last fixed high before the latest low.
    Enter when an M15 close goes above it by TMG, the first time since it formed (closes before that within TMG do not count).
    Two lows within 0.3 ATR4 around it = double bottom. Sell is the mirror. The M15 correction TL wait of TRIG=6 is kept."""
    i0,i1=MJ.searchsorted(t0,'left' if TRIGSAME else 'right'),MJ.searchsorted(tmax,'right'); a=max(0,MJ.searchsorted(t0-24*60))   # 12/27 TRIGSAME=1: the touch bar itself may be the neck break
    C=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[2]>=t0-2*1440 and r[7] and t0-4*60<r[7]<=tmax]
    tlb=min((r[7] for r in C),default=None)
    has=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[2]>=t0-2*1440 and r[0]<=tmax]
    zz=ZZ*a4; mg=float(os.environ.get('TMG','0'))*a4
    for i in range(i0,i1):
        t=int(MJ[i])
        if v*((Ml if v>0 else Mh)[i]-lv)<-1.0*a4: return (t,'失敗')
        _open=any(r[0]<=t and not (r[7] and r[7]<=t) for r in has) and (tlb is None or t<tlb)
        if _open and M15TL: continue   # 12/26 M15TL=0: do not wait for the M15 correction TL (the entry is then named 「TL未抜け→」)
        if BAND:   # 12/25 2003 #1・#8: a small M15 resistance band — two highs (buy) since the touch within BAND ATR4 — broken by a close: enter earlier
            P3=zigzag(a,i,0.3*a4); Q3=[p for p in P3 if p[0]==v and p[1]>=i0-8]
            if len(Q3)>=2 and abs(Q3[-1][2]-Q3[-2][2])<=BAND*a4:
                Lb=max(Q3[-1][2],Q3[-2][2]) if v>0 else min(Q3[-1][2],Q3[-2][2]); mb=Q3[-1][1]
                if not (v*(Mc[mb+1:i]-Lb)>mg).any() and v*(Mc[i]-Lb)>mg:
                    tl='TL抜け→' if tlb is not None and tlb<=t else ''
                    return (t,f"M15 {tl}抵抗帯ブレイク" if v>0 else f"M15 {tl}支持帯ブレイク")
        P=zigzag_m(a,i) if ZZM else zigzag(a,i,zz)
        Q=[p for p in P if p[0]==v]                     # buy: fixed highs (戻り高値 candidates)
        if not Q: continue
        q=Q[-1]; m=q[1]; L=q[2]
        if LH and _run4(v,t0)>=LHRUN and not (LH==2 and tlb is not None and tlb<=t):   # 12/25 (gated by LHRUN: only once the H4 wave has run; early in the wave a rough neck is fine)
        # M15 位置 #5: the 'neck' must be a lower high (buy) of an M15 correction, not just the last high of a rising M15 trend
            lw=[p for p in P if p[0]==-v and p[1]<m]
            if len(Q)>=2 and not ((v*(Q[-2][2]-L)>0) or (len(lw)>=2 and v*(lw[-2][2]-lw[-1][2])>0)): continue
        # 12/26 NECKH=1 (user: 「ダブルボトムにしろダウ転換にしろ、戻り高値・ネックラインの前に作った高値は、それより上にあってほしい。そこから押して
        # ダブルボトムを付けたか・ダウ転換したか」): buy — the M15 high before the neck must be above the neck (sell: the low before it below). Always, no wave gate.
        # NKM: by how much (ATR4) it must be above — 12/26 4H 05-08-11 (your 「絶対直す」) passed with the high before only 0.0004 above the neck (a rising M15 with a tiny dip)
        if NECKH and not (len(Q)>=2 and v*(Q[-2][2]-L)>NKM*a4): continue
        lows=[p for p in P if p[0]==-v and p[1]>m]      # a low fixed after it (the pullback bottom)
        bot=(Ml if v>0 else Mh)[m+1:i]
        if not len(bot) or v*(L-(bot.min() if v>0 else bot.max()))<PROM*a4: continue
        if (v*(Mc[m+1:i]-L)>mg).any(): continue         # already closed through it
        if v*(Mc[i]-L)>mg:
            tl='TL抜け→' if tlb is not None and tlb<=t else ('TL未抜け→' if _open else '')
            b=bot.min() if v>0 else bot.max(); pl=[p for p in P if p[0]==-v and p[1]<m]
            dbl=bool(pl) and abs(pl[-1][2]-b)<=0.3*a4 and v*(L-pl[-1][2])>=float(os.environ.get('DBP','0'))*a4
            if IMPX:   # 12/25 2003 #11, 2010 #1: after a strong push into the area (12 h move >= IMPX ATR4), no M15 double bottom — wait for the next turn
                k1=MJ.searchsorted(t0-12*60); s2=(Mh if v>0 else Ml)[k1:i0+1]
                if v*((s2.max() if v>0 else s2.min())-b)>=IMPX*a4:   # strong push: wait for this pullback's H1 correction TL to break (your △ at 02-20 08:15)
                    if dbl or not any(r[6]==v and r[2]>=t0-2*1440 and r[7] and r[7]<=t for r in CT['H1']): continue
            if NKDBG: print('NKDBG',t,v,'neck',m,L,'Q',[(p[1],p[2]) for p in Q[-3:]],'lows',[(p[1],p[2]) for p in P if p[0]==-v][-3:],'i',i,file=sys.stderr)   # 12/26 debug print only
            _ORIG[(v,int(t0),t)]=float(b)   # 12/25: the turn's origin (last M15 low before the neck break) = the stop
            return (t,f"M15 {tl}{('ダブルボトム' if v>0 else 'ダブルトップ') if dbl else 'ダウ転換'}")
    return None
def trig8(v,t0,tmax,lv,a4):
    """12/28 TRIGN=1 (user: 「ダウ転換がメイン。トレンド転換やから。ただそれだけじゃ遅いパターンがあるから、ダブルトップでのエントリーも入れましょう。早い方で入る」
    「線に刺さってストンと落ちた時はダブルトップにならないから、ダウ転換で入るは OK」「24 時間前から見るのはあり。確定するのが触れた後であればいい。
    その水平線でダブルトップを形成していることが確認できたらいい」). Buy shown (sell is the mirror). M15 zigzag (ZZ x ATR4) from 24 h before the touch, bars up to now only.
    ダウ転換: the lowest low since then = the move's bottom, which must be at the line (at most 1 ATR4 below it, at most TOUCHTOL above it);
      neck = the last fixed high before that bottom (the 戻り高値 the bottom was made from). A V bottom (stab and back) enters here.
    ダブルボトム: the last fixed high, the low after it (the bottom so far) and the fixed low before it within 0.3 ATR4 of each other, both at the line as above;
      neck = that high (between the two lows), DBP above the first low. Usually breaks before the ダウ転換 neck (it is the earlier entry).
    Enter at the first M15 close TMG beyond either neck after the touch; a neck already closed through after its bottom does not count; a neck must be PROM above the bottom.
    The same 失敗 rule (1 ATR4 beyond the line) and M15 correction TL naming as trig5."""
    i0,i1=MJ.searchsorted(t0,'left' if TRIGSAME else 'right'),MJ.searchsorted(tmax,'right'); a=max(0,MJ.searchsorted(t0-TRIGLB*60))   # 12/29 TRIGLB (user: 「24 時間で区切るのが本当にいいのか見た方がいい」): hours before the touch the M15 swings are read from (default 24 = as before)
    C=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[2]>=t0-2*1440 and r[7] and t0-4*60<r[7]<=tmax]
    tlb=min((r[7] for r in C),default=None)
    has=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[2]>=t0-2*1440 and r[0]<=tmax]
    zz=ZZ*a4; mg=float(os.environ.get('TMG','0'))*a4; X=(Ml if v>0 else Mh)
    sl_=TLS.get((v,int(t0)),0.0) if (TRIGB or TRIGBOT) else 0.0; ln=lambda j: lv+sl_*(float(MJ[j])-t0)   # 12/28 TRIGB=1 (user: 「直す案の 1、2、3、4 年で 1 回やってみよう」): ② a TL is compared at each bar's own time (its price then), not fixed at the touch
    at=(lambda x,j: -1.0*a4<=v*(x-ln(j))<=TOUCHTOL*a4) if (TRIGB or TRIGBOT) else (lambda x,j: -1.0*a4<=v*(x-lv)<=TOUCHTOL*a4)
    for i in range(i0,i1):
        t=int(MJ[i])
        if v*(X[i]-ln(i))<-1.0*a4: return (t,'失敗')
        if i-a<2: continue
        P=(zigzag_m(a,i) if ZZM else zigzag(a,i,zz))
        s_=a
        if TRIGB:   # ① the bottom = the lowest low from the start of the move into the line (the last fixed high before the touch), not the lowest of the 24 h
            hb=[p for p in P if p[0]==v and p[1]<i0]
            if hb: s_=hb[-1][1]
        seg=X[s_:i]   # 12/28 ZZM>0 (user: 「0.5ATR4、1.9ATR、この差を見たい」): the highs and lows as the chart's Dow points (ZZM x M15 ATR7)
        li=s_+int(seg.argmin() if v>0 else seg.argmax())
        if TRIGBOT==1:   # 12/29 B (user: 「線から測った底が本来見たいところ」): the low deepest beyond the line (TL at each bar's time); within 0.1 ATR4 of the deepest, the latest
            rel=v*(X[a:i]-(lv+sl_*(MJ[a:i].astype(float)-t0))); li=a+int(np.nonzero(rel<=rel.min()+0.1*a4)[0][-1])
        elif TRIGBOT==2:   # 12/29 (user: 「今エントリーしているところから M15 のトレンドを遡って初めて転換したところ」): the latest low = the low after the last fixed high
            Qf=[p for p in P if p[0]==v]
            if Qf and Qf[-1][1]+1<i: m_=Qf[-1][1]; sg=X[m_+1:i]; li=m_+1+int(sg.argmin() if v>0 else sg.argmax())
        if BOTRESET and TRIGBOT==0 and i>max(a,i0-3):   # 12/29 BOTRESET=1 (user: 「山は近いところを見てほしい」「1 回目と 2 回目でそれぞれダウ転換を見てほしい、損切りもそれで決める」): the bottom is taken again at each touch = the lowest since the touch hour (not the 24 h lowest)
            s0=max(a,i0-3); sg=X[s0:i]; li=s0+int(sg.argmin() if v>0 else sg.argmax())
        lo=float(X[li]); hit=[]
        H=[p for p in P if p[0]==v and p[1]<li]
        if BOTRESET and TRIGBOT==0: H=[p for p in H if v*(p[2]-lo)>=PROM*a4]   # 出入口 = the nearest fixed high before the bottom that stands PROM above it
        if at(lo,li) and H:
            L=H[-1][2]
            if v*(L-lo)>=PROM*a4 and not (v*(Mc[li+1:i]-L)>mg).any() and v*(Mc[i]-L)>mg: hit.append(('dow',H[-1],lo,li,None))
        Q=[p for p in P if p[0]==v]
        if Q:
            m,L=Q[-1][1],Q[-1][2]; bot=X[m+1:i]
            if len(bot):
                bi=m+1+int(bot.argmin() if v>0 else bot.argmax()); b=float(X[bi]); pl=[p for p in P if p[0]==-v and p[1]<m]
                if pl and abs(pl[-1][2]-b)<=0.3*a4 and at(b,bi) and at(pl[-1][2],pl[-1][1]) and v*(L-pl[-1][2])>=DBP_*a4 and v*(L-b)>=PROM*a4 \
                   and not (v*(Mc[m+1:i]-L)>mg).any() and v*(Mc[i]-L)>mg: hit.append(('db',Q[-1],b,bi,pl[-1]))
        if hit:
            k_,nk,b,bi,p1=([h for h in hit if h[0]=='db'] or hit)[0]
            _open=any(r[0]<=t and not (r[7] and r[7]<=t) for r in has) and (tlb is None or t<tlb)
            tl='TL抜け→' if tlb is not None and tlb<=t else ('TL未抜け→' if _open else '')
            _ORIG[(v,int(t0),t)]=float(b)
            NK[(v,int(t0),t)]=dict(k=k_,both=len(hit)>1,tn=int(MJ[nk[1]]),pn=float(nk[2]),tb=int(MJ[bi]),pb=float(b),t1=int(MJ[p1[1]]) if p1 else None,p1=float(p1[2]) if p1 else None,lv=float(lv),pr=round(float(v*(nk[2]-b)/a4),3),sl=sl_)   # pr = 出入口／ネック above the bottom (ATR4), for a later PROM choice (③ PROM unchanged)
            return (t,f"M15 {tl}{('ダブルボトム' if v>0 else 'ダブルトップ') if k_=='db' else 'ダウ転換'}")
    return None
NK={}
M15TL=int(os.environ.get('M15TL','1')); NECKH=int(os.environ.get('NECKH','0')); NKDBG=int(os.environ.get('NKDBG','0')); NKM=float(os.environ.get('NKM','0'))   # 12/26 (user: TL 待ちで遅れているかも): 0 = enter on the neck break without waiting for the M15 correction TL
ZZ=float(os.environ.get('ZZ','0.3')); BAND=float(os.environ.get('BAND','0')); HZX=int(os.environ.get('HZX','0')); RUNW=float(os.environ.get('RUNW','0')); DBPOS=float(os.environ.get('DBPOS','0')); LH=int(os.environ.get('LH','0')); OPP=float(os.environ.get('OPP','0')); CTR=float(os.environ.get('CTR','0')); LHRUN=float(os.environ.get('LHRUN','0')); IMPX=float(os.environ.get('IMPX','0')); RUNMAX=float(os.environ.get('RUNMAX','0'))
H1ONLY=int(os.environ.get('H1ONLY','0')); D1RUN=float(os.environ.get('D1RUN','0')); D1RNG=int(os.environ.get('D1RNG','0')); RMV=float(os.environ.get('RMV','0'))
if TRIG==7: trig=trig5
BOTRESET=int(os.environ.get('BOTRESET','0')); NOBLOCK=int(os.environ.get('NOBLOCK','0')); TRIGB=int(os.environ.get('TRIGB','0')); TRIGBOT=int(os.environ.get('TRIGBOT','0')); TRIGLB=float(os.environ.get('TRIGLB','24')); TLS={}; TRIGN=int(os.environ.get('TRIGN','0')); REARM=int(os.environ.get('REARM','0')); TLOG=int(os.environ.get('TLOG','0')); NEXT={}; DBP_=float(os.environ.get('DBP','0'))
if TRIGN: trig=trig8   # 12/28 TRIGN=1: ダウ転換 (main) or ダブルボトム (earlier), whichever breaks first, both at the line

_lv=base
yrs=sum((b-a)/525600 for _,a,b in WIN)
CTM15=float(os.environ.get('CTM15','-1')); CTOFF=int(os.environ.get('CTOFF','0')); CTH1C=int(os.environ.get('CTH1C','0'))   # CTH1C=1: the same test on H1 closes instead of M15 closes (user: 「1時間足の調整TL やから、1時間足の終値でどれぐらい離れて確定するか」)
if CTM15>=0:   # 12/27 (user: 「推進TL と調整TL の割れの定義を変えよう。調整TL、特に 1時間は、実体で明確に抜けてきたらエントリーしてもいい。その足と同時に 15 分足の転換も起きていれば」):
    # the H1 correction TL also counts as broken once an M15 bar closes CTM15 ATR4 or more beyond it (after its 2nd point). The 4H one and every propulsion TL keep the old break (a whole body of that TF's bar).
    _ct_ok0=ct_ok
    def ct_ok(v,t,tf,t0=None,a4=None):
        if tf!='H1' or a4 is None: return _ct_ok0(v,t,tf,t0)
        J=_TFJ['H1']
        for r in CT['H1']:
            if not (r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t) and (not REC or t0 is None or r[2]>=t0-BACK['H1'])): continue
            BJ,BC=(J,H1c) if CTH1C else (MJ,Mc)   # bar end times and closes of the bars tested
            i0,i1=BJ.searchsorted(r[4]+60,'right'),BJ.searchsorted(t,'right')
            if i1<=i0: return False
            if LVFIX: a,b=J.searchsorted(r[2]+_BLM['H1']),J.searchsorted(r[4]+_BLM['H1'])
            else: a,b=J.searchsorted(r[2],'right')-1,J.searchsorted(r[4],'right')-1
            k=J.searchsorted(BJ[i0:i1],'right')-1; lv=r[3]+(r[5]-r[3])*(k-a)/max(1,b-a) if b>a else r[5]
            if not (v*(BC[i0:i1]-lv)>=CTM15*a4).any(): return False
        return True
CTDIR=int(os.environ.get('CTDIR','0'))
if CTDIR:   # 12/30 (あなた「本当は売りの向きを基準に、押しの安値を結んだ上がる線は、H1 の向きに関係なく調整TL として待つべき。そのとおり」「一回もれを治してから考えよう」):
    # lines are filed by that TF's own Dow, so when H1 (H4) had turned against the trade, the pullback's line sits in PT as an opposite propulsion TL and the
    # correction-TL rule never saw it (AUDUSD 2015-06-30). CTDIR=1: an opposite H1 / H4 propulsion TL whose 1st point is inside this pullback (BACK, as REC) and that
    # is showing and not broken also has to be broken first — the same break test as that TF's correction TL (H1: an M15 close CTM15 ATR4 beyond, H4: its own break).
    _ct_ok1=ct_ok
    def ct_ok(v,t,tf,t0=None,a4=None):
        if not (_ct_ok1(v,t,tf,t0,a4) if a4 is not None else _ct_ok1(v,t,tf,t0)): return False
        if tf not in ('H4','H1') or t0 is None: return True
        J=_TFJ['H1']
        for r in PT[tf]:
            if not (r[6]==-v and r[0]<=t<r[1] and (not r[7] or r[7]>t) and r[2]>=t0-BACK[tf]): continue
            if tf=='H4' or a4 is None: return False
            BJ,BC=(J,H1c) if CTH1C else (MJ,Mc)
            i0,i1=BJ.searchsorted(r[4]+60,'right'),BJ.searchsorted(t,'right')
            if i1<=i0: return False
            if LVFIX: a,b=J.searchsorted(r[2]+_BLM['H1']),J.searchsorted(r[4]+_BLM['H1'])
            else: a,b=J.searchsorted(r[2],'right')-1,J.searchsorted(r[4],'right')-1
            k=J.searchsorted(BJ[i0:i1],'right')-1; lv=r[3]+(r[5]-r[3])*(k-a)/max(1,b-a) if b>a else r[5]
            if not (v*(BC[i0:i1]-lv)>=CTM15*a4).any(): return False
        return True
CT1NEW=int(os.environ.get('CT1NEW','0'))
if CT1NEW:   # 1/1 (あなた「調整 TL はフィックスしたところを今後回していきたい」「割れていなければそこでスルー」「何 ATR 越えたらありかは今後確かめる要素として記録して」):
    # the H1 correction TL is no longer tested with the old lines (ctl_ H1); instead each entry gets a record of the H1 line drawn by wavecls/pbline.line3:
    # l3 = line or not, its 2 points, when an H1 close broke it, whether that was before the entry, and how far the M15 close at the entry is beyond it (in H1 ATR).
    # The entries do not change by this record; making it a must = dropping entries with l3 'まだ' afterwards (a touch that fails is skipped, not waited on).
    sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/wavecls'); import pbline as _PL, pandas as _pd
    _w0 = min(w[1] for w in WIN); _w1 = max(w[2] for w in WIN)
    _PLD = _PL.load(SYM, str(_pd.Timestamp(_w0 * 60, unit='s').date()), str(_pd.Timestamp(_w1 * 60, unit='s').date()))
    _ct_ok2 = ct_ok
    def ct_ok(v, t, tf, t0=None, a4=None):
        if tf == 'H1': return True
        return _ct_ok2(v, t, tf, t0, a4) if a4 is not None else _ct_ok2(v, t, tf, t0)
    _L3C = {}
    def _l3(e):
        k_ = (e['v'], int(e['te']))
        if k_ in _L3C: return _L3C[k_]
        T, o, h, l, c, A, PV = _PLD; v = e['v']; te = int(e['te'])
        r = _PL.line3(_PLD, te, v)
        if not r: out = dict(has=0)
        else:
            s = 1 if v < 0 else -1; y = l if s > 0 else -h
            a, b = T.searchsorted(r[0]), T.searchsorted(r[2]); k = T.searchsorted(te, 'right') - 1
            lv = y[a] + (y[b] - y[a]) * (k - a) / max(1, b - a); lv = lv if s > 0 else -lv
            j = MJ.searchsorted(te, 'right') - 1; cl = float(Mc[j]) if j >= 0 else float('nan')
            out = dict(has=1, t1=int(r[0]), t2=int(r[2]), br=int(r[5]) if r[5] else None, brok=int(bool(r[5] and r[5] <= te)),
                       x=round(float(v * (cl - lv) / A[k]), 3) if A[k] > 0 else None)
        _L3C[k_] = out; return out
def _accept(e):
    if CT1NEW: e['l3'] = _l3(e)
    """all the rules that come after the trigger (12/25): the pullback's correction TLs, the stage rules, grounds still holding at the entry"""
    WHY[0]=''   # 12/27 E1: why the first M15 turn was not taken (shown on the review page)
    if CTOFF:   # 12/27 段 C（あなた「エリアによって、この条件で入っていいかは変わる」）: the correction-TL test only recorded (ct4 / ct1), not required
        e['ct4']=bool(ct_ok(e['v'],e['te'],'H4',e['t0'])); e['ct1']=bool(ct_ok(e['v'],e['te'],'H1',e['t0'],*((e['a4'],) if CTM15>=0 else ())))
    if not CTOFF and not ct_ok(e['v'],e['te'],'H4',e['t0']): WHY[0]='4H の調整TL がまだ割れていない'; return False
    if not CTOFF and not ct_ok(e['v'],e['te'],'H1',e['t0'],*((e['a4'],) if CTM15>=0 else ())): WHY[0]='1時間の調整TL がまだ割れていない'; return False
    if BR and BRF and not (stage(e['v'],e['t0'])!='伸び切り' or h4ct_broken(e['v'],e['t0'],e['te'])): return False
    if int(os.environ.get('WPT','0'))==2:   # 12/25 H4 の波 #7: count the waves from the first point of the unbroken H4 propulsion TL; 5th wave or later (WPN pullbacks) = too late
        _WPT_ON[0]=True; n2=npull(e['v'],e['t0']); _WPT_ON[0]=False
        if n2>=int(os.environ.get('WPN','4')) and not h4ct_broken(e['v'],e['t0'],e['te']): return False
    if RUNW:   # 12/25 TL comparison #3・#5・#9: the H4 wave already ran far from its origin (in ATR4) — a late chase
        v=e['v']; k=T4.searchsorted(e['t0'],'right')-1
        if S4[k][1]==v:
            while k>0 and S4[k-1][1]==v: k-=1
            j=MJ.searchsorted(e['t0'],'right')-1
            if v*(Mc[j]-S4[k][2])>=RUNW*e['a4']: return False
    if DBPOS and 'ダブル' in str(e.get('trig','')) and 'TL抜け' not in str(e.get('trig','')):
        # 12/25 user rule: a plain M15 double bottom/top is fine at the start of a strong move, not once the H4 wave has run
        v=e['v']; k=T4.searchsorted(e['t0'],'right')-1; rn=0.0
        if S4[k][1]==v:
            while k>0 and S4[k-1][1]==v: k-=1
            rn=v*(Mc[MJ.searchsorted(e['t0'],'right')-1]-S4[k][2])/e['a4']
        if npull(v,e['t0'])>=1 or rn>=DBPOS: return False
    if CTR:   # 12/25 抜き打ち #3-#6: against both the H4 and the H1 Dow while that H4 trend has already run CTR ATR4 — the environment is the other way
        v=e['v']; t=e['t0']; k1=SK['H1'].searchsorted(t,'right')-1; h1=DW['H1']['st'][k1][1] if k1>=0 else 0
        if h4tr(t)==-v and h1==-v and _run4(-v,t)>=CTR: return False
    if OPP:   # 12/25 懸念 #7: an unbroken opposite H4/D1 propulsion TL just ahead of the entry price (buying into resistance)
        v=e['v']; te=e['te']; px=Mc[MJ.searchsorted(te,'right')-1]
        if any(r[6]==-v and r[0]<=te<r[1] and (not r[7] or r[7]>te) and 0<=v*(lv_at(r,te)-px)<=OPP*e['a4'] for tf in ('H4','D1') for r in PT[tf]): return False
    if RUNMAX:   # 12/25 2003 #5: price already ran far from the pullback extreme before the turn — too late
        v=e['v']; i0=MJ.searchsorted(e['t0']-4*60); ie=MJ.searchsorted(e['te'],'right')-1; x_=(Ml if v>0 else Mh)[i0:ie+1]
        if v*(Mc[ie]-(x_.min() if v>0 else x_.max()))>RUNMAX*e['a4']: return False
    if FX:
        v=e['v']; i=MJ.searchsorted(e['t0'],'right')-1; x=(Ml if v>0 else Mh)[i-3:i+1]; x=float(x.min() if v>0 else x.max())
        G=grounds(v,e['t0'],x,e['a4']); e['g']=[g for g in G if alive_at(g,v,e['t0'],e['te'])]
        if not e['g']: WHY[0]='触れた所（'+e['line']+'）が、この時はまだ根拠に使えない'; return False
        e['line']='・'.join(sorted(set(g[1] for g in e['g'])))
        e['gx']=[dict(k=g[1],p=float(g[2]),**GEV.get((g[1],round(float(g[2]),5)),{})) if g[0]=='hz' else dict(k=g[1],t1=int(g[3][2]),p1=float(g[3][3]),t2=int(g[3][4]),p2=float(g[3][5])) for g in e['g']]   # 12/28 record: each ground's line and event
        # 12/27 (user: 「どこまで近づいたら反発とみなすか」「15 分の転換で入る時に、根拠の線からどれだけ離れているか」): record, per entry, for the closest ground:
        #   tdx = how far the pullback extreme stayed from the line at the touch (ATR4; + = short of the line, - = poked through)
        #   ldx = how far the entry price is from the same line at the entry (ATR4)
        ie_=MJ.searchsorted(e['te'],'right')-1; pe_=float(Mc[ie_]); D_=[]
        for g in e['g']:
            l0=g[2] if g[2] is not None else lv_at(g[3],e['t0']); l1=g[2] if g[2] is not None else lv_at(g[3],e['te'])
            D_.append((abs(v*(x-l0)),v*(x-l0)/e['a4'],v*(pe_-l1)/e['a4'],g[1]))
        d_=min(D_); e['tdx'],e['ldx'],e['gnear']=float(d_[1]),float(d_[2]),d_[3]
        if FX>=3 and not (stage(v,e['t0'])=='初め' or any(g[0]=='hz' for g in e['g'])): return False
        if H1ONLY and all(g[1]=='推進TL H1' for g in e['g']): return False   # 12/25 7b C4・D4: an H1 propulsion TL alone is too weak
    v=e['v']; t=e['t0']; te=e['te']; px=Mc[MJ.searchsorted(te,'right')-1]
    if D1RUN or D1RNG:
        SDd=DW['D1']['st']; kd=SK['D1'].searchsorted(t,'right')-1; ad=AD[_DJ2.searchsorted(t,'right')-1]
    if D1RUN and kd>=0 and SDd[kd][1]==v:   # 12/25 7b A1 (2018 #15: 6 daily ATR from the daily origin = 'ran far'): the daily trend has already run far
        k=kd
        while k>0 and SDd[k-1][1]==v: k-=1
        if v*(px-SDd[k][2])>=D1RUN*ad: return False
    if D1RNG and kd>=0:   # 12/25 7b A2 (1-5): daily range = the daily Dow flips often (>=2 in 60 days) and MA20 is flat (moved < 1 daily ATR in 10 days)
        fl=sum(1 for i in range(1,kd+1) if SDd[i][0]>=t-60*1440 and SDd[i][1]!=SDd[i-1][1])
        j=_DJ2.searchsorted(t,'right')-1; ma=lambda q:Dc[max(0,q-19):q+1].mean()
        if fl>=2 and abs(ma(j)-ma(j-10))<ad: return False
    if RMV:   # 12/25 7b B2 (2-4): at the return move to a broken H4 propulsion TL of our side (for a buy: under a broken up line, within RMV ATR4)
        if any(r[6]==v and r[7] and te-10*1440<=r[7]<=te and 0<=v*(lv_at(r,te)-px)<=RMV*e['a4'] for r in PT['H4']): return False
    if CHASE and e.get('ft') is not None:   # 12/27 CHASE (user: 「追撃は位置が悪い」; E1DIAG: entries 1 ATR4 or more past the first M15 trigger of the pullback = 2R 23%):
        # the first M15 trigger (neck break) since 1 h before the pullback's first touch; entering CHASE ATR4 or more past it = a chase, no entry
        # 12/27 fix: the first trigger = the earliest of (a) M15 triggers the touches of the last 12 h produced (TRL) and (b) a neck break since 1 h before this touch
        # (as E1DIAG counts them; the pullback's first touch alone reached back days in a long H4 leg, 1時間 18-04-26)
        v=e['v']; i_=MJ.searchsorted(e['t0'],'right')-1; x_=(Ml if v>0 else Mh)[i_-3:i_+1]; x_=float(x_.min() if v>0 else x_.max())
        r_=trig(v,e['t0']-60,e['te']-1,x_,e['a4'])
        c_=[q for q in TRL if q[0]==v and e['t0']-12*60<=q[1]<e['te']]+([(v,r_[0])] if r_ and r_[1] not in ('失敗','時間切れ') and r_[0]<e['te'] else [])
        if c_:
            ie_=MJ.searchsorted(e['te'],'right')-1; i1_=MJ.searchsorted(min(q[1] for q in c_),'right')-1
            if v*(Mc[ie_]-Mc[i1_])>=CHASE*e['a4']: WHY[0]='追撃（最初のきっかけより遠い）'; return False
    return True
def episodes(viewf,name,a,b):
    """as cand_v2, but a candidate the later rules reject does not end the pullback: the next touch in it is still looked at (12/25 #7)"""
    global ZZM,TRIGBOT
    E=[]; v_end={1:-1e9,-1:-1e9}
    for i in range(MJ.searchsorted(a),MJ.searchsorted(b)):
        t=int(MJ[i])
        if i%4 and not TOUCH15: continue   # 12/27 TOUCH15=1 (user: 「15分ごとに確認してなかったのがマジで欠陥」): look for a touch on every M15 bar, not once an hour
        for v in (1,-1):
            if t<v_end[v] or (VIEW not in('any','rule2') and viewf(name,t) not in (v,2)) or (VIEW=='rule2' and not _ok2(v,t)): continue   # 12/25: VIEW=any = no view gate, both sides
            a4=A4[HJ.searchsorted(t,'right')-1]; x=(Ml if v>0 else Mh)[i-3:i+1]; x=x.min() if v>0 else x.max()
            hit=[(p,k) for p,k in levels(v,t) if -0.3*a4<=v*(x-p)<=TOUCHTOL*a4]   # 12/27 TOUCHTOL (default 0.3): how far short of the level (buy: above it) still counts as a touch
            if not hit: continue
            hp=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==v]; leg=hp[-1][0] if hp else -1
            FT.setdefault((v,leg),t)   # 12/27 CHASE: the first touch of this pullback
            hit=[(p,k) for p,k in hit if (NEXT.get((v,leg,k,round(p/(0.3*a4))),-1)<=t if REARM else (v,leg,k,round(p/(0.3*a4))) not in USED)]   # 12/28 REARM=1 (user: 「1 回目の反発では形にならず、2 回目の反発で形になることがある。2 回とも根拠が出たら 2 回とも入る」): the line can be touched again once the last touch on it is over
            if not hit: continue
            if E1FIRST and (v,leg) in FIRST: SKIP.append(dict(v=v,t0=t,first_t0=FIRST[(v,leg)][0],first_te=FIRST[(v,leg)][1],first_trig=FIRST[(v,leg)][2],why=(FIRST[(v,leg)][3] if len(FIRST[(v,leg)])>3 else ''))); continue   # 12/27 E1FIRST=1 (user: 「15分転換で入るのは固定。その時に入れないならスルー。後の転換で追撃しない」):
            # only the first M15 turn in a pullback (the same H4 leg) is judged; after it (entered or not) no later turn in that pullback is used
            lv,k=hit[0]
            if LINESW: _tl=any('TL' in kk for _,kk in hit); ZZM,TRIGBOT=(0.0,0) if _tl else (2.2,2)
            for p,kk in hit: USED.add((v,leg,kk,round(p/(0.3*a4))))
            if TRIGBOT and 'TL' in k:   # 12/29: the touched TL's slope from its own two points (grounds), nearest in price
                _x=(Ml if v>0 else Mh)[i-3:i+1]; _x=float(_x.min() if v>0 else _x.max())
                tg=[g for g in grounds(v,t,_x,a4) if g[0]!='hz' and g[1]==k]
                if tg:
                    g_=min(tg,key=lambda g:abs(float(lv_at(g[3],t))-lv)); TLS[(v,int(t))]=(float(lv_at(g_[3],t+60))-float(lv_at(g_[3],t)))/60.0   # the line's own price function
            elif TRIGB and 'TL' in k:   # ② the touched TL's slope per minute: the same kind's level an hour before, nearest in price
                pp=[p for p,kk in levels(v,t-60) if kk==k]
                if pp:
                    p0=min(pp,key=lambda p:abs(p-lv))
                    if abs(p0-lv)<=1.0*a4: TLS[(v,int(t))]=(lv-p0)/60.0
            r=trig(v,t,t+TOUCHH*60,lv,a4)   # 12/28 TOUCHH (user: 「触れてから入るまで 24 時間以上は切っちゃって大丈夫。本来意図してるやつじゃない」): hours a touch waits for the M15 trigger (was 48)
            if E1FIRST and r and r[1] not in ('失敗','時間切れ'): FIRST[(v,leg)]=(t,r[0],r[1])
            te=r[0] if r else t+2*1440
            if REARM:
                for p,kk in hit: NEXT[(v,leg,kk,round(p/(0.3*a4)))]=int(r[0] if r else t+TOUCHH*60)+15
            e=dict(v=v,t0=t,te=te,trig=(r[1] if r else '時間切れ'),line='・'.join(sorted(set(k for _,k in hit))),a4=a4)
            e['hk']='・'.join(sorted(set(k for _,k in hit)))   # 12/29: the lines touched (these set LINESW's size and bottom), kept as they are; e['line'] can be renamed later by the ground check
            e['ft']=None if (v,leg) in ENTLEG else FT[(v,leg)]   # a second entry in the pullback is left as it is (user: 「2 回目の入りは今はそのまま」)
            if CHASE and e['trig'] not in('失敗','時間切れ'): TRL.append((v,te))
            e['nk']=NK.get((v,int(t),int(te))) if TRIGN else None; e['lv']=float(lv); e['ob']=_ORIG.get((v,int(t),int(te)))   # 12/29 (found by verify8): the turn's bottom for the stop, kept now — a later trig call with the same key could overwrite _ORIG
            if TLOG and e['trig'] in('失敗','時間切れ'): LOG.append(dict(v=v,leg=leg,t0=t,te=int(te) if r else None,trig=e['trig'],line=e['line'],lv=float(lv),a4=float(a4),ok=False,why='入らず'))   # 12/28 TLOG=1: touches that ended with no entry (record)
            if E1DIAG and e['trig'] not in('失敗','時間切れ'):   # 12/27 E1DIAG=1: log every M15 trigger the touches produced, taken or not, with the reason
                ok_=_accept(e); LOG.append(dict(v=v,leg=leg,t0=t,te=te,trig=e['trig'],line=e['line'],ok=bool(ok_),why=('' if ok_ else (WHY[0] or 'ほかの条件'))))
                if CTREC and not ok_ and WHY[0] in ('4H の調整TL がまだ割れていない','1時間の調整TL がまだ割れていない'):   # 12/30 CTREC=1 (user: 「後追いはできる」「フラグ付けとこう」): a touch the correction-TL rule stopped — would it have entered without that rule? (record only; the run's entries do not change)
                    w_=WHY[0]; c_=dict(e); globals()['CTOFF']=1
                    try: ok2=_accept(c_)
                    finally: globals()['CTOFF']=0
                    LOG[-1]['ctx']=bool(ok2)
                    if ok2: c_['ctwhy']=w_; CTX.append(c_)
                    WHY[0]=w_
            if e['trig'] not in('失敗','時間切れ') and NEWEP and not _accept(e):
                if E1FIRST and FIRST.get((v,leg),(0,0))[1]==te: FIRST[(v,leg)]=FIRST[(v,leg)][:3]+(WHY[0] or 'ほかの条件',)
                continue
            E.append(e)
            if e['trig'] not in('失敗','時間切れ'): ENTLEG.add((v,leg))
            if not (TRIG==7 and e['trig']=='時間切れ') and not NOBLOCK: v_end[v]=te+60   # 12/29 NOBLOCK=1 (user: 「触れるたびに全部見てもらったらいい。同じ位置で 2 回入るのは後で切れる」): an entry or a 失敗 no longer stops the next touch of the same side (the same line still waits for its own touch: REARM)   # 12/25: a touch that never triggered does not block the next touch for 2 days
    return E
CTREC=int(os.environ.get('CTREC','0')); CTX=[]; TLUP=int(os.environ.get('TLUP','0'))
NEWEP=int(os.environ.get('NEWEP','0')); E1FIRST=int(os.environ.get('E1FIRST','0')); FIRST={}; SKIP=[]; WHY=['']; E1DIAG=int(os.environ.get('E1DIAG','0')); TOUCH15=int(os.environ.get('TOUCH15','0')); TRIGSAME=int(os.environ.get('TRIGSAME','0')); TOUCHTOL=float(os.environ.get('TOUCHTOL','0.3')); CHASE=float(os.environ.get('CHASE','0')); FT={}; ENTLEG=set(); TRL=[]; LOG=[]
E_=[]; USED.clear()
VIEW=os.environ.get('VIEW','u')
if VIEW=='any': pass   # 12/25: u = your view (from marks), h4 = the H4 Dow, v1 = view_v1.json (H4 Dow + waits)
if VIEW=='v1':
    _V1=json.load(open(f'{SP}/long20/view_v1.json'))
    def _vf(n,t):
        p=[e for e in _V1[n] if e[0]<=t]; return p[-1][1] if p else None
elif VIEW=='h4':
    def _vf(n,t): return h4tr(t)
elif VIEW=='rule2':
    # 12/25 抜き打ち #3-#6: a side against the H4 Dow only once the H4 propulsion TL of that H4 trend broke (within RB days); RD1=1 also asks the D1 Dow not against unless the D1 TL broke
    _RB=float(os.environ.get('RB','10'))*1440
    def _ctb2(v,t,tf,bk): return any(r[6]==-v and r[7] and t-bk<=r[7]<=t for r in PT[tf])
    def _vf(n,t):
        h4=h4tr(t)
        return 2 if (_ctb2(1,t,'H4',_RB) or _ctb2(-1,t,'H4',_RB)) and False else h4
    def _ok2(v,t):
        if h4tr(t)==v: return True
        return _ctb2(v,t,'H4',_RB) or _ctb2(v,t,'D1',3*_RB)
elif VIEW=='rule':
    # 12/25 view by conditions (VIEW_PLAN): the H4 Dow side, or the H1 Dow side when the opposite H4 (10 d) / D1 (30 d) propulsion TL broke
    _S1=DW['H1']['st']
    def _h1tr(t): k=SK['H1'].searchsorted(t,'right')-1; return _S1[k][1] if k>=0 else 0
    def _ctb(v,t,tf,bk): return any(r[6]==-v and r[7] and t-bk<=r[7]<=t for r in PT[tf])
    def _vf(n,t):
        h4=h4tr(t); h1=_h1tr(t)
        if h1 and h1!=h4 and (_ctb(h1,t,'H4',10*1440) or _ctb(h1,t,'D1',30*1440)): return 2   # both sides allowed
        return h4
elif VIEW=='h4x':
    # 12/25: H4 Dow, but turn early (your 先回り): the H4 trend's own propulsion TL (H4 or D1) broke within XB days and the H1 Dow already turned
    S1=DW['H1']['st']; XB=float(os.environ.get('XB','10'))
    def h1tr(t): k=SK['H1'].searchsorted(t,'right')-1; return S1[k][1] if k>=0 else 0
    def _vf(n,t):
        tr=h4tr(t)
        if tr and h1tr(t)==-tr and any(r[6]==tr and r[7] and t-XB*1440<=r[7]<=t for tf in os.environ.get('XTF','H4,D1').split(',') for r in PT[tf]): return -tr
        return tr
else:
    def _vf(n,t): return uview(t)
for name,a,b in WIN: E_+=episodes(_vf,name,a,b)
ent=[e for e in E_ if e['trig'] not in('失敗','時間切れ') and (CTOFF or ct_ok(e['v'],e['te'],'H4',e['t0'])) and (CTOFF or ct_ok(e['v'],e['te'],'H1',e['t0'],*((e['a4'],) if CTM15>=0 else ())))]
if BR and BRF: ent=[e for e in ent if stage(e['v'],e['t0'])!='伸び切り' or h4ct_broken(e['v'],e['t0'],e['te'])]
if FX:
    def _ok(e):
        v=e['v']; i=MJ.searchsorted(e['t0'],'right')-1; x=(Ml if v>0 else Mh)[i-3:i+1]; x=float(x.min() if v>0 else x.max())
        G=grounds(v,e['t0'],x,e['a4']); e['g']=[g for g in G if alive_at(g,v,e['t0'],e['te'])]
        if e['g']: e['line']='・'.join(sorted(set(g[1] for g in e['g'])))
        return bool(e['g'])
    ent=[e for e in ent if _ok(e)]
    if FX>=3: ent=[e for e in ent if stage(e['v'],e['t0'])=='初め' or any(g[0]=='hz' for g in e['g'])]
got=[o for o in M if any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for e in ent)]
print(f"R1={R1} R2={R2} R3={R3}: 候補 {len(ent)/yrs:.0f}/年、印 {len(got)}/{len(M)}")
def _outcome(e,BUF=0.1,DAYS=30):
    # 12/25 (user): stop only, no exit rule. Stop = beyond the pullback extreme (M15, t0-4h..te) by BUF ATR4. Then follow M15 bars up to DAYS days:
    # mfe = the furthest move in R before the stop is hit (a bar that touches both counts as stopped first).
    v=e['v']; ie=MJ.searchsorted(e['te'],'right')-1; a4=A4[HJ.searchsorted(e['t0'],'right')-1]; px=float(Mc[ie])
    i0=MJ.searchsorted(e['t0']-4*60); ex=float(Ml[i0:ie+1].min() if v>0 else Mh[i0:ie+1].max())
    if os.environ.get('SLM','turn')=='turn' and e.get('ob') is not None: ex=e['ob']
    elif os.environ.get('SLM','turn')=='turn' and (v,int(e['t0']),int(e['te'])) in _ORIG: ex=_ORIG[(v,int(e['t0']),int(e['te']))]
    sl=ex-v*BUF*a4; R=v*(px-sl)
    end=MJ.searchsorted(e['te']+DAYS*1440,'right'); mfe=0.0; hit=None
    for i in range(ie+1,min(end,len(MJ))):
        if v*((Ml[i] if v>0 else Mh[i])-sl)<=0: hit=int(MJ[i]); break
        mfe=max(mfe,v*((Mh[i] if v>0 else Ml[i])-px)/R)
    return dict(px=px,sl=float(sl),R=float(R),Ra4=float(R/a4),mfe=float(mfe),stop=hit,orig=(v,int(e['t0']),int(e['te'])) in _ORIG)
HZREC=int(os.environ.get('HZREC','0'))
def _hzrec(e):
    """1/1 HZREC=1 (あなた「水平線からどれだけ抜けたか、越える前にどれだけ上がってきたか（エネルギーを使いすぎていないか）を記録に付けて」): record only.
    For an entry whose touched lines include 前の高値 or 出入口 (H4): the H4 bar that made the level (its high = lv, buy), the first H4 close beyond it after that,
    bx = how far that close is beyond the level, up = that close minus the lowest low between the high and the break (the run-up), nb = H4 bars from that low
    to the break; bx and up in ATR4 at the break. Sell is the mirror. Same as wavecls/hzx2.py."""
    ks = [x for x in e['hk'].split('・') if x in ('前の高値', '出入口')]
    if not ks: return None
    v = e['v']; lv = e['lv']; j0 = HJ.searchsorted(e['t0'], 'right') - 1; y = Hh if v > 0 else Hl
    i0 = next((i for i in range(j0 - 1, max(0, j0 - 600), -1) if abs(y[i] - lv) <= 1e-7 + 1e-9 * abs(lv)), None)
    if i0 is None: return dict(k=ks[0], found=0)
    kb = next((i for i in range(i0 + 1, j0 + 1) if v * (Hc[i] - lv) > 0), None)
    if kb is None: return dict(k=ks[0], found=0)
    z = (Hl if v > 0 else -Hh)[i0:kb + 1]; il = i0 + int(np.argmin(z)); lo = (Hl if v > 0 else Hh)[il]; a = A4[kb]
    return dict(k=ks[0], found=1, bx=round(float(v * (Hc[kb] - lv) / a), 3), up=round(float(v * (Hc[kb] - lo) / a), 3), nb=int(kb - il), tb=int(HJ[kb]))
def _feat(e):
    # 12/26: every condition as a value, so filters can be tried afterwards on many years
    v=e['v']; t=e['t0']; te=e['te']; a4=e['a4']; ie=MJ.searchsorted(te,'right')-1; px=float(Mc[ie])
    k1=SK['H1'].searchsorted(t,'right')-1; h1=DW['H1']['st'][k1][1] if k1>=0 else 0
    SDd=DW['D1']['st']; kd=SK['D1'].searchsorted(t,'right')-1; ad=float(AD[_DJ2.searchsorted(t,'right')-1]); d1=SDd[kd][1] if kd>=0 else 0
    d1run=0.0
    if d1==v:
        k=kd
        while k>0 and SDd[k-1][1]==v: k-=1
        d1run=float(v*(px-SDd[k][2])/ad)
    fl=sum(1 for i in range(1,kd+1) if SDd[i][0]>=t-60*1440 and SDd[i][1]!=SDd[i-1][1]); j=_DJ2.searchsorted(t,'right')-1
    ma=lambda q:Dc[max(0,q-19):q+1].mean(); flat=bool(abs(ma(j)-ma(j-10))<ad)
    i0=MJ.searchsorted(t-4*60); x_=(Ml if v>0 else Mh)[i0:ie+1]; far=float(v*(px-(x_.min() if v>0 else x_.max()))/a4)
    k=T4.searchsorted(t,'right')-1; runw=0.0
    if S4[k][1]==v:
        while k>0 and S4[k-1][1]==v: k-=1
        runw=float(v*(Mc[MJ.searchsorted(t,'right')-1]-S4[k][2])/a4)
    opp=any(r[6]==-v and r[0]<=te<r[1] and (not r[7] or r[7]>te) and 0<=v*(lv_at(r,te)-px)<=a4 for tf in ('H4','D1') for r in PT[tf])
    G=e.get('g') or []
    # 12/26 B: for an entry against the H4 Dow, how long ago the opposite propulsion TL (for a buy: the H4/D1 down line) broke (days, None = not broken in 30 days)
    ob=[(te-r[7])/1440 for tf in ('H4','D1') for r in PT[tf] if r[6]==-v and r[7] and te-30*1440<=r[7]<=te]
    # 12/27 label (user: 「波の初めで入りたい形は、調整トレンドラインを抜けているかどうか。検証の時の目安としてフラグで入れておいて」):
    # whether a correction TL of this pullback (against the trade, drawn in the last 5 days) on each TF had broken by the entry
    ctb={tf_:any((r[5]-r[3])*v<0 and r[2]>=t-5*1440 and r[7] and r[7]<=te for r in CT.get(tf_,[])) for tf_ in ('D1','H4','H1')}
    return dict(ctbD1=ctb['D1'],ctbH4=ctb['H4'],ctbH1=ctb['H1'],oppbrk=min(ob) if ob else None,h4=int(h4tr(t)*v),h1=int(h1*v),d1=int(d1*v),d1run=d1run,d1flip=fl,d1flat=flat,far=far,runw=runw,run4m=float(_run4(-v,t)),opp=bool(opp),
        npull=int(npull(v,t)),stage=stage(v,t),hz=any(g[0]=='hz' for g in G),h1only=bool(G) and all(g[1]=='推進TL H1' for g in G),
        kinds=sorted(set(g[1] for g in G)),a4=float(a4),ad=ad)
if TLUP:   # 12/30 TLUP=1 (user: 「H4 で高値更新が起きたら、その H1 の TL は H4 で引ける。そこからは H4 の線として」「必ず 2 点とも H4、もしくは 2 点とも D1」): the touched H1 (H4) TL counts as an H4 (D1) line
    # by wavecls/tlup.py (a: both points are Dow points of the bigger TF and it made a new high after the 2nd point; b: a line of the bigger TF's Dow points at the same place). Names only — the entries do not change.
    # Kept: hk0 / line0 (the old names) and tlup = {old kind: [new kind, time it counts as the bigger TF's line, 'a' or 'b']}.
    import importlib.util as _iu
    _sp=_iu.spec_from_file_location('tlup',os.path.join(os.path.dirname(os.path.abspath(__file__)),'wavecls','tlup.py')); _TU=_iu.module_from_spec(_sp); _sp.loader.exec_module(_TU)
    for e in ent:
        e['hk0'],e['line0'],e['tlup']=e['hk'],e['line'],{}
        ed=dict(t0=int(e['t0']),v=int(e['v']),a4=float(e['a4']),lv=float(e['lv']))
        for k in ('推進TL H1','推進TL H4'):
            if k not in e['hk'].split('・') and k not in e['line'].split('・'): continue
            tf,big=('H1','H4') if k.endswith('H1') else ('H4','D1')
            ups=[u for u in (_TU.up_time(r,tf,big,ed['t0'],ed['a4']) for r in _TU.line_of(ed,tf)) if u is not None]
            if ups: e['tlup'][k]=['推進TL '+big,int(min(ups)),'a']; continue
            bl=_TU.big_line(ed,big)
            if bl: e['tlup'][k]=['推進TL '+big,int(min(x[2] for x in bl)),'b']
        ren=lambda s_: '・'.join(sorted(set(e['tlup'][k][0] if k in e['tlup'] else k for k in s_.split('・'))))
        e['hk'],e['line']=ren(e['hk']),ren(e['line'])
RECX=int(os.environ.get('RECX','0'))
def _recx(e):
    """1/1 RECX=1 (あなた「作っていない記録を作って」): records only, the entry does not change. Distances in ATR4 (a4x) and in R (Rx, the main stop).
    sl2: ダブルボトム（トップ）の左の底（山）の 0.1 ATR4 外の損切り（あなた「左は記録して計算できるように」）と、その損切りでの R・mfe・損切りにかかった時刻。
    age: 水平線の根拠ごとに、できてから（砦・前の高値・出入口は抜けた H4 の足、2回止まったは 2 回目）触れるまでの日数（B5 砦の古さ）。
    tlx: 推進 TL の根拠ごとに、入りの時に線から入りの向きにどれだけ離れていたか（あなた「推進 TL をブレイクしすぎ」）。
    m15: 入りの時に M15 の線をどれだけ越えていたか（あなた「M15 のライン割れが甘い」）：ネック・出入口から（nk）、触れた後に割れた M15 の調整 TL から（ct、一番浅いもの・割れた足の終値での越え幅も）。
    res: 入りの先の抵抗（A2b とその H4 版、水平線）：入りの向きの先にある、まだ割れていない逆向きの日足・H4 の推進 TL、逆向きの水平線（砦・前の高値・出入口・2回止まった）、
         まだ抜けていない H4 のダウの高値（売りなら安値）の今のものと 1 つ前。それぞれ一番近いものまで。"""
    v=e['v']; te=int(e['te']); t0=int(e['t0']); o=_outcome(e); px,R=o['px'],o['R']; a4=A4[HJ.searchsorted(t0,'right')-1]; ie=MJ.searchsorted(te,'right')-1
    d=lambda x:dict(a4x=round(x/a4,3),Rx=round(x/R,3)) if R>0 else dict(a4x=round(x/a4,3),Rx=None)
    out={}
    nk=e.get('nk') or {}
    if nk.get('k')=='db' and nk.get('p1') is not None:
        sl2=nk['p1']-v*0.1*a4; R2_=v*(px-sl2); mfe=0.0; hit=None
        if R2_>0:
            end=MJ.searchsorted(te+30*1440,'right')
            for i in range(ie+1,min(end,len(MJ))):
                if v*((Ml[i] if v>0 else Mh[i])-sl2)<=0: hit=int(MJ[i]); break
                mfe=max(mfe,v*((Mh[i] if v>0 else Ml[i])-px)/R2_)
        out['sl2']=dict(sl=float(sl2),R=float(R2_),Ra4=round(float(R2_/a4),3),mfe=round(float(mfe),3),stop=hit)
    out['age']=[dict(k=g['k'],days=round((t0-g['ev'])/1440,2)) for g in e.get('gx') or [] if 'p' in g and g.get('ev')]
    def _dw(tf,t):   # 1/1 (user: 「H1・H4 の TL で、その時間足のダウと逆なら入らない、は印だけ。入りは残す」): that TF's Dow at t, in the entry direction (1 same, -1 against, 0 none)
        k=SK[tf].searchsorted(t,'right')-1; return int(DW[tf]['st'][k][1]*v) if k>=0 else 0
    out['tlx']=[dict(k=g[1],dow=_dw(g[1].split()[-1],t0),**d(v*(px-lv_at(g[3],te)))) for g in e.get('g') or [] if g[0]=='tl']
    m={}
    if nk.get('pn') is not None: m['nk']=d(v*(px-nk['pn']))
    C=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[7] and t0-4*60<r[7]<=te]
    if C:
        xs=[(v*(px-lv_at(r,te)),r) for r in C]; x,r=min(xs,key=lambda z:z[0]); k=MJ.searchsorted(r[7],'right')-1
        m['ct']=dict(n=len(C),**d(x),brk=d(v*(float(Mc[k])-lv_at(r,int(MJ[k]))))['a4x'])
    out['m15']=m
    res={}
    for tf in ('D1','H4'):
        L=[v*(lv_at(r,te)-px) for r in PT[tf] if r[6]==-v and r[0]<=te<r[1] and (not r[7] or r[7]>te)]
        L=[x for x in L if x>0]
        if L: res['tl'+tf]=d(min(L))
    H=[(p,k) for p,k in hz_new(-v,te)+door(-v,te)+twice(-v,te) if v*(p-px)>0]
    if H: p,k=min(H,key=lambda z:v*(z[0]-px)); res['hz']=dict(k=k,**d(v*(p-px)))
    j=HJ.searchsorted(te,'right')-1
    hi=[r for r in P4[:PK['H4'].searchsorted(te,'right')] if r[1]==v and r[2]>=te-120*1440]
    hi=[r for r in hi if not (v*(Hc[HJ.searchsorted(r[2],'right'):j+1]-r[3])>0).any() and v*(r[3]-px)>0][-2:]   # not yet closed beyond: the current H4 high and the one before
    if hi: res['h4hi']=[dict(t=int(r[2]),**d(v*(r[3]-px))) for r in hi[::-1]]
    out['res']=res
    return out
if os.environ.get('DUMP') and CTREC: json.dump([dict(v=c['v'],t0=c['t0'],te=c['te'],line=c['line'],hk=c.get('hk'),lv=c.get('lv'),ctwhy=c['ctwhy'],**_outcome(c)) for c in CTX],open(os.environ['DUMP'].replace('.json','_ctx.json'),'w'),ensure_ascii=False)
if os.environ.get('DUMP') and E1DIAG:
    # 12/27 E1 (user: 「俺が遅いと言った所は、もっと早く入れる M15 がある。その差分がなぜか見たい」):
    # for each entry, every M15 trigger (neck break, as trig5 reads it) from 12 h before the touch up to the entry
    for e in ent:
        v=e['v']; i=MJ.searchsorted(e['t0'],'right')-1; x_=(Ml if v>0 else Mh)[i-3:i+1]; x_=float(x_.min() if v>0 else x_.max())
        pre=[]; s_=e['t0']-12*60
        while len(pre)<12:
            r_=trig(v,s_,e['te']-1,x_,e['a4'])
            if not r_ or r_[1] in ('失敗','時間切れ') or r_[0]>=e['te']: break
            pre.append([int(r_[0]),r_[1]]); s_=r_[0]
        e['pre']=pre
    json.dump(dict(log=LOG,pre={f"{e['te']}_{e['v']}":e['pre'] for e in ent}),open(os.environ['DUMP'].replace('.json','_diag.json'),'w'),ensure_ascii=False)
if os.environ.get('DUMP') and E1FIRST: json.dump(SKIP,open(os.environ['DUMP'].replace('.json','_skip.json'),'w'))
if os.environ.get('DUMP'): json.dump([dict(v=e['v'],t0=e['t0'],te=e['te'],line=e['line'],trig=str(e.get('trig','')),tdx=e.get('tdx'),ldx=e.get('ldx'),gnear=e.get('gnear'),gx=e.get('gx'),nk=e.get('nk'),hk=e.get('hk'),lv=e.get('lv'),ct4=e.get('ct4'),ct1=e.get('ct1'),l3=e.get('l3'),**({'hzr':_hzrec(e)} if HZREC else {}),**({'rx':_recx(e)} if RECX else {}),**({'hk0':e['hk0'],'line0':e['line0'],'tlup':e['tlup']} if TLUP else {}),**_outcome(e),**_feat(e)) for e in ent],open(os.environ['DUMP'],'w'))
if os.environ.get('TAB'):
    import collections
    T=collections.Counter(); G=collections.Counter()
    for e in ent:
        n=npull(e['v'],e['t0']); ph='初め（H4 の押し 0〜1 回）' if n<=1 else '進んだ（2 回以上）'
        ks=e['line'].split('・'); k='H1 推進TL だけ' if ks==['推進TL H1'] else ('H4・日足の線あり' if any(x in ('推進TL H4','推進TL D1') for x in ks) else ('砦' if '砦' in ks else ('前の高値' if '前の高値' in ks else e['line'])))
        hit=any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
        T[(ph,k)]+=1; G[(ph,k)]+=hit
    for key in sorted(T): print(key,'候補',round(T[key]/yrs),'/年  取った',G[key],f'（{G[key]/T[key]:.0%}）')

P1=DW['H1']['piv']; K1=PK['H1']
def h1feat(v,t0,te):
    """the pullback against v: its start = the extreme of v's move in the 10 days before t0. H1 pivots (known by te) after it.
    hh = higher highs against v (for a sell: H1 highs above the previous H1 high), hl = higher lows, depth/speed in ATR4."""
    i0=MJ.searchsorted(t0-10*1440); i1=MJ.searchsorted(t0,'right')
    seg=(Mh if v>0 else Ml)[i0:i1]; k=int(seg.argmax() if v>0 else seg.argmin()); ts=int(MJ[i0+k]); ex=float(seg[k])
    Q=[r for r in P1[:K1.searchsorted(te,'right')] if r[2]>=ts]
    hi=[r[3] for r in Q if r[1]==-v]; lo=[r[3] for r in Q if r[1]==v]   # against v: for a sell (v=-1) 'hi' = H1 highs
    hh=sum(1 for a,b in zip(hi,hi[1:]) if -v*(b-a)>0); hl=sum(1 for a,b in zip(lo,lo[1:]) if -v*(b-a)>0)
    j=MJ.searchsorted(te,'right')-1; a4=A4[HJ.searchsorted(te,'right')-1]
    pull=(Ml if v>0 else Mh)[i0+k:j+1]; pe=float(pull.min() if v>0 else pull.max())
    depth=abs(ex-pe)/a4; hrs=max(1,(te-ts)/60)
    return dict(hh=hh,hl=hl,depth=depth,speed=depth/hrs*24)
if os.environ.get('H1F'):
    import collections
    rows=[]
    for e in ent:
        hit=any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
        rows.append((h1feat(e['v'],e['t0'],e['te']),hit,e))
    def tab(name,key):
        T=collections.Counter();G=collections.Counter()
        for d,h,e in rows: k=key(d); T[k]+=1; G[k]+=h
        print(name); [print('   ',k,'候補',round(T[k]/yrs),'/年 取った',G[k],f'({G[k]/T[k]:.0%})') for k in sorted(T)]
    tab('H1 の高値の切り上げ（押し・戻りの中）',lambda d:min(d['hh'],3))
    tab('H1 の安値の切り上げ',lambda d:min(d['hl'],3))
    tab('切り上げ（高値と安値の両方）',lambda d:(d['hh']>=1 and d['hl']>=1))
    tab('戻りの深さ ATR4',lambda d:min(int(d['depth']*2)/2,4))
    tab('戻りの勢い ATR4/日',lambda d:min(int(d['speed']*2)/2,3))
def h1now(v,t0,te):
    """at the entry te: the last two H1 lows and highs against v (for a sell: are H1 lows and highs still rising?), whether the last
    H1 low (for a sell) was broken by an H1 close before te, and the last leg into the area (last H1 pivot of v's side -> the extreme) in ATR4 per day"""
    Q=[r for r in P1[:K1.searchsorted(te,'right')]][-8:]
    lo=[r for r in Q if r[1]==v]; hi=[r for r in Q if r[1]==-v]   # sell v=-1: lo = H1 lows (r[1]==-1)... 
    up_lo=len(lo)>=2 and -v*(lo[-1][3]-lo[-2][3])>0; up_hi=len(hi)>=2 and -v*(hi[-1][3]-hi[-2][3])>0
    j=H1J.searchsorted(te,'right')-1; brk=False
    if lo:
        k0=H1J.searchsorted(lo[-1][2],'right'); brk=bool((v*(H1c[k0:j+1]-lo[-1][3])>0).any())
    a4=A4[HJ.searchsorted(te,'right')-1]; i=MJ.searchsorted(t0,'right')-1; x=(Ml if v>0 else Mh)[i-3:i+1]; x=float(x.min() if v>0 else x.max())
    leg=None
    if lo:
        leg=abs(x-lo[-1][3])/a4/max(1,(t0-lo[-1][2])/60)*24
    return dict(up=(up_lo and up_hi),up_lo=up_lo,up_hi=up_hi,brk=brk,leg=leg)
if os.environ.get('H1N'):
    import collections
    rows=[(h1now(e['v'],e['t0'],e['te']),any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M),e) for e in ent]
    def tab(name,key):
        T=collections.Counter();G=collections.Counter()
        for d,h,e in rows: k=key(d,e); T[k]+=1; G[k]+=h
        print(name); [print('   ',k,'候補',round(T[k]/yrs),'/年 取った',G[k],f'({G[k]/T[k]:.0%})') for k in sorted(T,key=str)]
    hz=lambda e:'H4の場所' if any(x in e['line'] for x in ('砦','前の高値','推進TL H4','推進TL D1')) else 'H1の線だけ'
    tab('入る時に H1 がまだ逆向きの切り上げの形（高値と安値）',lambda d,e:(d['up'],hz(e)))
    tab('H1 の安値だけ切り上げ',lambda d,e:(d['up_lo'],hz(e)))
    tab('最後の H1 の山谷を、入る前に H1 終値で抜けたか',lambda d,e:(d['brk'],hz(e)))
    tab('最後の上げの勢い ATR4/日',lambda d,e:(None if d['leg'] is None else min(int(d['leg']),4),hz(e)))
if os.environ.get('H1C'):
    fd=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
    import datetime
    for t0,te,nm in ((21123825,None,'#1 10-03-01 入ってもいい（懸念）'),(21239025,None,'#3 10-05-20 入らない'),(21113685,None,'前回#8 10-02-22 警戒')):
        e=min(E_,key=lambda e:abs(e['t0']-t0)) 
        d=h1now(e['v'],e['t0'],e['te']); Q=[r for r in P1[:K1.searchsorted(e['te'],'right')]][-6:]
        print(nm,'t0',fd(e['t0']),'te',fd(e['te']),d,[('高' if r[1]>0 else '安',fd(r[2]),r[3]) for r in Q])
if os.environ.get('COMBO'):
    import collections
    T=collections.Counter();G=collections.Counter()
    for e in ent:
        n=npull(e['v'],e['t0']); ph=stage(e['v'],e['t0']) if BR else ('初め' if n<=1 else '進んだ')
        ks=set(e['line'].split('・')); ks={'推進TL H4・日足' if k in('推進TL H4','推進TL D1') else k for k in ks}
        k=(ph,' + '.join(sorted(ks)))
        hit=any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
        T[k]+=1;G[k]+=hit
    for k in sorted(T): print(f"{k[0]} | {k[1]:<28} 候補 {T[k]/yrs:4.1f}/年 取った {G[k]:2d}/{T[k]:2d}")
if os.environ.get('TDIAG'):
    import collections
    lost=[]
    for o in M:
        s=1 if o['type']=='pb' else -1
        m=[e for e in E_ if e['v']==s and e['t0']-4*60<=o['t1']<=e['te']+8*60]
        if not m: continue
        e=min(m,key=lambda e:abs(e['t0']-o['t1']))
        ok=e['trig'] not in('失敗','時間切れ') and (CTOFF or ct_ok(e['v'],e['te'],'H4',e['t0'])) and (CTOFF or ct_ok(e['v'],e['te'],'H1',e['t0'],*((e['a4'],) if CTM15>=0 else ())))
        if ok: continue
        C=[r for r in CT['M15'] if (r[5]-r[3])*s<0 and r[2]>=e['t0']-2*1440 and r[7] and e['t0']-4*60<r[7]<=e['t0']+2*1440]
        C2=[r for r in CT['M15'] if (r[5]-r[3])*s<0 and r[7] and e['t0']-4*60<r[7]<=e['t0']+2*1440]
        lost.append((e['trig'],'今の押しのTLあり' if C else ('古いTLならあり' if C2 else 'M15 TL なし'), round((o['t1']-e['t0'])/60,1)))
    print(collections.Counter((a,b) for a,b,c in lost)); print('印は押しに触れてから何時間後か',sorted(c for a,b,c in lost))
