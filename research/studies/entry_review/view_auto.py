"""Auto view v1 = H4 auto Dow direction, set to 'wait' when D1 has built the opposite structure (B: two rising lows and a broken
in-between high against a D1 downtrend, mirrored). Compared bar by bar (H4) with the user's view marks."""
import sys,json,datetime,numpy as np
O=json.load(open(sys.argv[1]))['objs']; V=sorted([o for o in O if o['type'] in('tu','td','tn')],key=lambda o:o['t1'])
D={tf:json.load(open(f'review/data/dow_EURUSD_{tf}.json')) for tf in ('H4','D1')}
def trend(tf,t):
    st=D[tf]['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1; return st[i][1] if i>=0 else 0
def piv(tf,t,k): return [r for r in D[tf]['piv'] if r[4]<=t and r[1]==k]
RET=float(sys.argv[2]) if len(sys.argv)>2 else 0.6
def B(s,t):          # D1 trend = s, but D1 built the opposite structure and the rally got back most of the way to the D1 protected level
    if trend('D1',t)!=s: return False
    st=D['D1']['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1; prot=st[i][2]
    lo=piv('D1',t,-1); hi=piv('D1',t,1)
    if len(lo)<2 or len(hi)<2: return False
    if s<0:
        ext=min(r[3] for r in lo if r[2]>=st[i][3]) if any(r[2]>=st[i][3] for r in lo) else lo[-1][3]
        if (hi[-1][3]-ext) < RET*(prot-ext): return False
    else:
        ext=max(r[3] for r in hi if r[2]>=st[i][3]) if any(r[2]>=st[i][3] for r in hi) else hi[-1][3]
        if (ext-lo[-1][3]) < RET*(ext-prot): return False
    if s<0:   # want to sell; worry: rising lows and a broken high
        return len(lo)>=2 and len(hi)>=2 and lo[-1][3]>lo[-2][3] and hi[-1][3]>hi[-2][3] and hi[-1][2]>lo[-2][2]
    return len(lo)>=2 and len(hi)>=2 and hi[-1][3]<hi[-2][3] and lo[-1][3]<lo[-2][3] and lo[-1][2]>hi[-2][2]
def user(t):
    v=0; 
    for o in V:
        if o['t1']<=t: v={'tu':1,'td':-1,'tn':0}[o['type']]
    return v
def auto(t,useB=True):
    s=trend('H4',t)
    return 0 if useB and B(s,t) else s
a0,a1=V[0]['t1'],V[-1]['t1']+20*1440; ts=np.arange(a0,a1,240)
for useB in (False,True):
    u=np.array([user(t) for t in ts]); a=np.array([auto(t,useB) for t in ts])
    print(('自動ダウのみ' if not useB else '自動ダウ＋B'),f'一致 {np.mean(u==a):.0%}', '| あなた買い/売りの時に自動が逆', f'{np.mean((u!=0)&(a==-u)):.0%}', '| あなた様子見の時 自動も様子見', f'{np.mean(a[u==0]==0):.0%}')
g=lambda t:datetime.datetime.utcfromtimestamp(t*60).strftime('%y-%m-%d')
print('\n自動ダウ＋B の切り替わり')
p=None
for t in ts:
    x=auto(t)
    if x!=p: print(g(t),{1:'買い',-1:'売り',0:'様子見'}[x],'| あなた',{1:'買い',-1:'売り',0:'様子見'}[user(t)]); p=x
