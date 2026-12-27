# 12/27 (user: 「戻り高値は出入口で拾ってるはず。拾えてないところがあるならチェック」): for each entry PHTR=1 removed (prior high only),
#  is its 前の高値 the 戻り高値 (the last H4 high before the H4 Dow turned to the entry direction = the 出入口 level), and if so why 出入口 did not pick it.
#  Run inside cand_v7's set-up (exec up to the episode loop), one year per process. Out: JSON lines on stdout.
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
G=[e for e in json.load(open(os.environ['GONE'])) if WIN[0][1]<=e['te']<WIN[-1][2]]
for e in G:
    v,t,px,a=e['v'],e['t0'],e['px'],e['a4']
    L=[p for p,k in hz_new(v,t) if k=='前の高値']
    if not L: print(json.dumps(dict(te=e['te'],v=v,res='前の高値なし'))); continue
    p=min(L,key=lambda q:abs(q-px))
    r=[x for x in P4[:PK['H4'].searchsorted(t,'right')] if x[1]==v and abs(x[3]-p)<1e-9][-1]
    st_hi=int(S4[T4.searchsorted(r[2],'right')-1][1])
    # the H4 turn to v after this high
    k=T4.searchsorted(r[2],'right')-1; kk=[i for i in range(k,T4.searchsorted(t,'right')) if S4[i][1]==v and (i==0 or S4[i-1][1]!=v)]
    ret=None
    if kk:
        tt=S4[kk[0]][0]; H=[x for x in P4[:PK['H4'].searchsorted(tt,'right')] if x[1]==v and x[2]<tt]
        ret=bool(H and abs(H[-1][3]-p)<1e-9)
    kn=T4.searchsorted(t,'right')-1; now_v=int(S4[kn][1])==v
    tt0=None
    if now_v:
        k2=kn
        while k2>0 and S4[k2-1][1]==v: k2-=1
        tt0=S4[k2][0]
    print(json.dumps(dict(te=e['te'],v=v,mfe=e['mfe'],st_hi=st_hi,ret=ret,now_v=now_v,days=(t-tt0)/1440 if tt0 else None,
        turn_this=bool(kk and tt0==S4[kk[0]][0]),door=[q for q,_ in door(v,t)],res='ok')))
