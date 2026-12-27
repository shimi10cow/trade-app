"""Review the user's own H4/H1 trend lines: propulsion or correction (by the user's view at the time it was drawn), where its points are,
and how it relates to the auto propulsion line on show at that time."""
import json,datetime,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/envtype.py').read().split("TFM={")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
PT=json.load(open(f'{SP}/review/data/ptl_EURUSD.json'))
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if not o.get('del')]
EV=sorted([(o['t1'],{'tu':1,'td':-1,'tn':0}[o['type']]) for o in O if o['type'] in('tu','td','tn')])
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
val=lambda r,t:r[3]+(r[5]-r[3])/(r[4]-r[2])*(t-r[2])
rows=[]
for u in O:
    if u['type']!='t' or u.get('tf') not in('H4','H1'): continue
    tf=u['tf']; (t1,p1),(t2,p2)=sorted([(u['t1'],u['p1']),(u['t2'],u['p2'])])
    side=1 if p2>p1 else -1; rt=u.get('rt') or t2; rt=rt if rt>=t2 else t2; v=uview(rt)
    kind='推進' if v==side else ('調整' if v==-side else '目線なし')
    a=a4(t2); tol=(0.3 if tf=='H4' else 0.2)*a
    S=st(tf,t1); dowsame=S[1]==side
    # trend origin of the auto Dow in the line's direction
    k=SK[tf].searchsorted(t2,'right')-1; trs=DW[tf]['st'][k][1]
    shown=[r for r in PT[tf] if r[6]==side and r[0]<=rt<=r[1]]
    before=[r for r in PT[tf] if r[6]==side and r[0]<=rt and r[1]>=t2-30*1440]
    same=lambda r:abs(val(r,t1)-p1)<=tol and abs(val(r,t2)-p2)<=tol
    rel='表示中の自動の線と同じ' if any(same(r) for r in shown) else ('前に表示された自動の線と同じ' if any(same(r) for r in before) else '自動にない')
    if rel=='自動にない':
        if st(tf,t2)[1]!=side: rel='自動にない：自動ダウがまだ逆'
        else:
            k0=k
            while k0>0 and DW[tf]['st'][k0-1][1]==side: k0-=1
            tc=DW[tf]['st'][k0][0]; Jx,hx,lx=(HJ,Hh,Hl) if tf=='H4' else (None,None,None)
            if tf=='H4':
                i0,i1=HJ.searchsorted(tc-20*1440),HJ.searchsorted(t2,'right'); org=(lx[i0:i1].min() if side>0 else hx[i0:i1].max())
                rel='自動にない：1点目が起点' if abs(org-p1)<=tol else '自動にない：1点目が起点でない'
            else: rel='自動にない：ダウ同じ'
    sl_u=(p2-p1)/(t2-t1)
    cmp=''
    if shown and rel!='表示中の自動の線と同じ':
        r=shown[-1]; sl_a=(r[5]-r[3])/(r[4]-r[2]); cmp='あなたの方が緩い' if abs(sl_u)<abs(sl_a) else 'あなたの方が急'
    # is the user's line broken by a whole body at the time it was drawn?
    J,o_,c_=(HJ,None,Hc)
    rows.append(dict(tf=tf,when=f(t1),kind=kind,side=side,days=round((t2-t1)/1440,1),drawn_after=round((rt-t2)/1440,1),rel=rel,cmp=cmp))
X=pd.DataFrame(rows)
for tf,g in X.groupby('tf'):
    print(f'■ {tf}（{len(g)} 本）'); print(' 種類:',g.kind.value_counts().to_dict())
    for k,h in g.groupby('kind'):
        print(f'  {k}: {h.rel.value_counts().to_dict()}  緩い/急 {h.cmp.value_counts().to_dict()}  2点の間 中央 {h.days.median()} 日  2点目から引くまで 中央 {h.drawn_after.median()} 日')
X.to_json(f'{SP}/long20/tlreview.json',orient='records',force_ascii=False)
