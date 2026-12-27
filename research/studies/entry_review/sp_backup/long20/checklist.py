"""Draft checklist for each pinpoint mark (▲▼), from the user's own way of reading (docs/DISCRETION_NOTES.md §2-§7).
Everything uses only what was known at the close of the entry bar. Also lists look-alike places with no mark ("why not here?")."""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP); sys.path.insert(0,SP+'/long20')
from rvlib import server_to_jst_min
import importlib.util
spec=importlib.util.spec_from_file_location('lc',SP+'/long20/lines_chk.py')
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def atr(d,n=14):
    pc=d.c.shift(); tr=np.maximum(d.h-d.l,np.maximum((d.h-pc).abs(),(d.l-pc).abs())); return tr.ewm(alpha=1/n).mean().values
O=json.load(open(sys.argv[1]))['objs']; marks=sorted([o for o in O if o['type'] in('pb','ps')],key=lambda o:o['t1'])
a0=marks[0]['t1']-120*1440; b0=marks[-1]['t1']+10*1440
def fr(rule,tf):
    d=(m if rule is None else m.resample(rule).agg(agg).dropna()).copy(); d['J']=server_to_jst_min(pd.DatetimeIndex(d.index)); d=d.reset_index(drop=True)
    d=d[(d.J>=a0-200*1440)&(d.J<=b0)].reset_index(drop=True); d['atr']=atr(d); d['ma20']=d.c.rolling(20).mean(); d['ma75']=d.c.rolling(75).mean(); return d
F={'M15':fr(None,'M15'),'H1':fr('1h','H1'),'H4':fr('4h','H4')}
TFM={'M15':15,'H1':60,'H4':240,'D1':1440}
DW={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json')) for tf in ['D1','H4','H1','M15']}
def ctl(X, s, N, k=2, depth=1.0):
    hi = X.h.values if s > 0 else -X.l.values; lo = X.l.values if s > 0 else -X.h.values; cl = X.c.values if s > 0 else -X.c.values
    at = X.atr.values; mm = len(X); piv = np.zeros(mm, bool)
    for i in range(k, mm - k): piv[i] = hi[i] >= hi[i - k:i + k + 1].max()
    ev = []; used = set()
    for t in range(N, mm):
        w = np.arange(t - N, t - k); pw = w[piv[w]]
        if len(pw) < 2: continue
        a = pw[np.argmax(hi[pw])]
        if a in used: continue
        later = pw[pw > a]
        if not len(later): continue
        sl = (hi[later] - hi[a]) / (later - a); j = later[np.argmax(sl)]; kk = sl.max()
        if kk >= 0 or lo[a:t].min() > hi[a] - depth * at[t - 1]: continue
        seg = np.arange(j + 1, t)
        if len(seg) and np.any(cl[seg] > hi[a] + kk * (seg - a)): used.add(a); continue
        if cl[t] > hi[a] + kk * (t - a): used.add(a); ev.append(t)
    return ev
CT={tf:{s:F[tf].J.values[ctl(F[tf],s,96 if tf=='M15' else 40)]+TFM[tf] for s in (1,-1)} for tf in F}
def trend(tf,t):
    st=DW[tf]['st']; k=np.searchsorted([r[0] for r in st],t,'right')-1
    if k<0: return 0,None
    cur=st[k][1]; j=k
    while j>0 and st[j-1][1]==cur: j-=1
    return cur,st[j][0]
def pivs(tf,t,kind,since=None):     # pivots known by t (latest version of each id)
    P={}
    for r in DW[tf]['piv']:
        if r[4]>t: break
        P[r[0]]=r
    return [r for r in P.values() if r[1]==kind and (since is None or r[2]>=since)]
def A4(t): H=F['H4']; return H.atr.values[H.J.searchsorted(t,'right')-2]
def recent(tf,s,t,win): return any(t-win<=c<=t for c in CT[tf][s])
def flip(tf,s,t,win):
    cur,since=trend(tf,t); return cur==s and since is not None and t-since<=win
# user lines
def lv(l,t):
    if l['type']=='b': return (min(l['p1'],l['p2']),max(l['p1'],l['p2']))
    if not l.get('t2') or l['t2']==l['t1']: return None
    v=l['p1']+(l['p2']-l['p1'])*(t-l['t1'])/(l['t2']-l['t1']); return (v,v)
def user_support(s,te,ext,A,lines):
    for l in lines:
        sup=l['type']=='b' or (l['type']=='t' and l.get('t2') and np.sign(l['p2']-l['p1'])==s and l.get('tf') in('H4','D1'))
        if not sup or te<min(l['t1'],l.get('t2') or l['t1']): continue
        if l['type']=='b' and te>max(l['t1'],l['t2'])+5*1440: continue
        v=lv(l,te)
        if v and v[0]-0.3*A<=ext<=v[1]+0.3*A: return True
    return False
def check(s,te,lines,P=None):
    H1=F['H1']; i1=H1.J.searchsorted(te,'right'); w=H1.iloc[max(0,i1-24):i1]
    ext=w.l.min() if s>0 else w.h.max(); A=A4(te); P=P if P is not None else H1.c.values[i1-1]
    c={}
    tw,_=trend('D1',te); c['日足 同じ向き']=tw==s
    t4,since4=trend('H4',te); c['H4 同じ向き']=t4==s
    if t4==s:
        n=len(pivs('H4',te,-s,since4-6*1440 if since4 else None)); c['H4 転換の初動(押し2回目まで)']=n<=2
        leg=(P-min(F['H4'][F['H4'].J>=since4-3*1440].l.min(),P))/A if s>0 else (max(F['H4'][F['H4'].J>=since4-3*1440].h.max(),P)-P)/A
        c['H4 大きく動いた後(10ATR超)']=leg>10
    else: c['H4 転換の初動(押し2回目まで)']=False; c['H4 大きく動いた後(10ATR超)']=False
    # H1 GC count
    ma20=H1.ma20.values[:i1]; ma75=H1.ma75.values[:i1]; x=np.where(np.sign(ma20-ma75)==s)[0]
    if len(x) and x[-1]==i1-1:
        j=i1-1
        while j>0 and np.sign(ma20[j-1]-ma75[j-1])==s: j-=1
        n=len(pivs('H1',te,-s,int(H1.J.values[j]))); c['H1 GC後 1・2回目の押し']=n<=2
    else: c['H1 GC後 1・2回目の押し']=False
    # place
    br=[r for r in pivs('H4',te,s) if r[4]<te and ((H1.c.values[:i1]>r[3]).any() if s>0 else (H1.c.values[:i1]<r[3]).any())]
    br=sorted(br,key=lambda r:r[2])[-3:]
    c['場所: H4 出入口']=any(abs(ext-r[3])<=0.3*A for r in br)
    lows=[r[3] for r in pivs('H4',te,-s) if te-r[2]<=60*1440]
    c['場所: H4 2回反発ライン']=any(abs(ext-(a+b)/2)<=0.3*A for i,a in enumerate(lows) for b in lows[i+1:] if abs(a-b)<=0.25*A)
    c['場所: H4 20MA まで押した']=bool(((w.l if s>0 else w.h)<=F['H4'].ma20.values[F['H4'].J.searchsorted(te,'right')-1]).any()) if s>0 else bool((w.h>=F['H4'].ma20.values[F['H4'].J.searchsorted(te,'right')-1]).any())
    c['場所: あなたの支え線']=user_support(s,te,ext,A,lines)
    # end of the pullback
    c['終わり: H4 調整TLブレイク(48h)']=recent('H4',s,te,2880)
    c['終わり: H1 調整TLブレイク(24h)']=recent('H1',s,te,1440)
    c['終わり: H1 ダウ転換(24h)']=flip('H1',s,te,1440)
    c['きっかけ: M15 調整TLブレイク(4h)']=recent('M15',s,te,240)
    c['きっかけ: M15 ダウ転換(4h)']=flip('M15',s,te,240)
    # room: 1:3 before the daily swing on the other side
    R=abs(P-ext) or A*0.1; opp=[r[3] for r in pivs('D1',te,s) if (r[3]-P)*s>0]; room=(min(opp,key=lambda v:abs(v-P))-P)*s/R if opp else 99
    c['入らない: 1:3 の前に日足の山']=room<3
    return c
def mfe(s,t,P):
    M=F['M15']; w=M[(M.J>=t)&(M.J<t+5*1440)]; A=A4(t)
    return ((w.h.max()-P)/A,(P-w.l.min())/A) if s>0 else ((P-w.l.min())/A,(w.h.max()-P)/A)
f=lambda t: pd.Timestamp(t*60,unit='s').strftime('%y-%m-%d %H:%M')
rows=[]
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60)
    L=[l for l in O if l['type'] in('t','b') and l.get('rt',0)<=o.get('rt',te)]
    c=check(s,te,L,o['p1']); u,d=mfe(s,te,o['p1']); rows.append(('▲' if s>0 else '▼',f(o['t1']),c,u,d,o.get('why') or []))
keys=list(rows[0][2].keys())
pd.to_pickle(rows,SP+'/long20/checklist_rows.pkl')
print('|項目|'+'|'.join(r[0]+r[1][3:8] for r in rows)+'|計|'); print('|---'*(len(rows)+2)+'|')
for k in keys: print(f'|{k}|'+'|'.join('✓' if r[2][k] else '・' for r in rows)+f'|{sum(r[2][k] for r in rows)}|')
print('|5日の伸び/逆行(ATR)|'+'|'.join(f'{r[3]:.1f}/{r[4]:.1f}' for r in rows)+'||')
# draft sentence in the user's words
def text(s,c):
    side='上昇' if s>0 else '下降'; out=[]
    out.append(('H4 '+side+('の転換の初動' if c['H4 転換の初動(押し2回目まで)'] else 'の途中')) if c['H4 同じ向き'] else 'H4 は自動ではまだ逆向き（大局の判断が先）')
    if c['日足 同じ向き']: out[-1]+='・日足も同じ向き'
    if c['H4 大きく動いた後(10ATR超)']: out.append('H4 でかなり動いた後')
    NM={'場所: あなたの支え線':'自分の支え線','場所: H4 出入口':'H4 出入口','場所: H4 2回反発ライン':'H4 2回反発ライン','場所: H4 20MA まで押した':'H4 20MA'}
    pl=[v for k,v in NM.items() if c[k]]
    out.append(('押しが' + '・'.join(pl) + 'まで来て') if pl else '押しの場所は自動では見つからず')
    en=[k[4:].split('(')[0].strip() for k in ('終わり: H4 調整TLブレイク(48h)','終わり: H1 調整TLブレイク(24h)','終わり: H1 ダウ転換(24h)') if c[k]]
    out.append(('・'.join(en) + 'で押しが終わり') if en else '押しの終わりは自動では見つからず')
    tr=[k[5:].split('(')[0].strip() for k in ('きっかけ: M15 調整TLブレイク(4h)','きっかけ: M15 ダウ転換(4h)') if c[k]]
    out.append(('・'.join(tr) + 'で GO') if tr else 'M15 のきっかけは自動では見つからず')
    if c['入らない: 1:3 の前に日足の山']: out.append('（注意：1:3 の前に日足の山）')
    return '、'.join(out)
HOLD=(2008,2015,2020)
JS={'at':pd.Timestamp.now().strftime('%Y-%m-%d'),'marks':{},'look':[]}
for o,r in zip(marks,rows):
    s=1 if o['type']=='pb' else -1; JS['marks'][o['id']]={'items':[[k,bool(v)] for k,v in r[2].items()],'text':text(s,r[2])}
# look-alikes: H1 bars (close) in the same period, same H4 direction, H1 CTL break within 24h and M15 trigger within 4h, no mark within 24h
print('\n## 同じ形で▲▼がない所')
H1=F['H1']; seen=[]; Lall=[l for l in O if l['type'] in('t','b')]
for s in (1,-1):
    for te in sorted(set(CT['M15'][s])):
        if trend('H4',te)[0]!=s or not recent('H1',s,te,1440): continue
        if not any(abs(te-o['t1'])<=10*1440 for o in marks): continue      # only around the stretches already replayed
        if pd.Timestamp(te*60,unit='s').year in HOLD: continue
        if any(abs(te-o['t1'])<=1440 for o in marks) or any(abs(te-x)<=1440 for x in seen): continue
        c=check(s,te,Lall)
        if not any(c[k] for k in ('場所: あなたの支え線','場所: H4 出入口','場所: H4 2回反発ライン','場所: H4 20MA まで押した')): continue
        seen.append(te); JS['look'].append({'id':f'EURUSD-{int(te)-15}','t':int(te)-15,'s':s,'items':[[k,bool(v)] for k,v in c.items()],'text':text(s,c)}); i=H1.J.searchsorted(te,'right'); u,d=mfe(s,te,H1.c.values[i-1])
        print(('買' if s>0 else '売'),f(te-15),'場所:'+('支え線 ' if c['場所: あなたの支え線'] else '')+('出入口 ' if c['場所: H4 出入口'] else '')+('2回反発 ' if c['場所: H4 2回反発ライン'] else '')+('H4 20MA' if c['場所: H4 20MA まで押した'] else ''),'| 初動' if c['H4 転換の初動(押し2回目まで)'] else '| 途中','| GC1・2回目' if c['H1 GC後 1・2回目の押し'] else '','| 1:3NG' if c['入らない: 1:3 の前に日足の山'] else '',f'| 5日 {u:.1f}/{d:.1f}')

JS['look'].sort(key=lambda x:x['t']); open(SP+'/review/data/check_EURUSD.json','w').write(json.dumps(JS,ensure_ascii=False,separators=(',',':'))); print('look',len(JS['look']))
