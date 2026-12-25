"""12/25 step 3 of the rules-first plan: every candidate of 2018 (window 25220000-25445000) from the branch draft (ENTRY_BRANCHES.md),
in time order, for you to answer 入る／見送る. Shows the grounds it touched (numbered), the pullback's correction TLs, the stage,
the trigger type, and the H1 higher-low concern."""
import os,sys,json,datetime
os.environ.update(RUNW='9',HZX='10',VIEW='any',BR='1',TRIG='7',ZZ='0.5',STGN='1',IMPX='3',RUNMAX='3.5',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3')
src=open('long20/cand_v7.py').read()
exec(src)
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
A,B=25220000,25445000
out=[]
def _tr(tf,t): k=SK[tf].searchsorted(t,'right')-1; return DW[tf]['st'][k][1] if k>=0 else 0
def _ctb(v,t,tf,bk): return any(r[6]==-v and r[7] and t-bk<=r[7]<=t for r in PT[tf])
def _rule(e):   # 12/25 view by conditions: H4 Dow, or H1 Dow + the opposite H4 / D1 propulsion TL broken
    v,t=e['v'],e['t0']; return _tr('H4',t)==v or (_tr('H1',t)==v and (_ctb(v,t,'H4',10*1440) or _ctb(v,t,'D1',30*1440)))
SEL=[e for e in ent if _rule(e) and uview(e['t0'])==-e['v']]
for e in sorted(SEL,key=lambda e:e['t0']):   # 12/25: the candidates the conditions give against your view (15)
    v,t0,te=e['v'],e['t0'],e['te']; i=MJ.searchsorted(t0,'right')-1; x=(Ml if v>0 else Mh)[i-3:i+1]; x=float(x.min() if v>0 else x.max()); a4=e['a4']
    lns=[];desc=[];n=0; P={'転換':[],'水平線':[],'推進トレンドライン':[],'調整トレンドライン':[],'きっかけ':[],'H4 の波':[],'日足の波':[],'懸念':[],'参考':[]}
    TFJ={'D1':'日足','H4':'H4','H1':'H1','M15':'M15'}
    HZN={'砦':'H4 砦','前の高値':'H4 前回高値' if v>0 else 'H4 前回安値','出入口':'H4 出入口','2回止まった':'H4 2回止まった水平線'}
    for g in e['g']:
        k=g[1]; p=g[2]; n+=1
        if g[0]=='tl':
            tf=k.split()[1]; r=g[3]
            lns.append(dict(n=n,k='ptl',tf=tf,ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],te+180),br=r[7])); desc.append(f"({n}) {k} {f(r[2])}→{f(r[4])}")
            P['推進トレンドライン'].append(dict(t=f"({n}) {TFJ[tf]} 推進トレンドライン",d=f"{f(r[2])}→{f(r[4])}",s='g'))
        else:
            nm=k if k!='前の高値' else ('前の高値' if v>0 else '前の安値')
            # 12/25 (user): draw a level from the H4 high / low that made it (2回止まった: from the first of the two)
            a4_=e['a4']; PP=[r for r in P4[:PK['H4'].searchsorted(t0,'right')] if r[2]>=t0-120*1440 and abs(r[3]-p)<=(0.3*a4_ if k=='2回止まった' else 1e-6)]
            ta_=(PP[0][2] if k=='2回止まった' else PP[-1][2]) if PP else t0-3*1440
            lns.append(dict(n=n,k='hz',tf='H4',ta=ta_,pa=p,tb=te,pb=p,t0=ta_,t1=te+180,br=0)); desc.append(f"({n}) {nm} {p:.5f}")
            P['水平線'].append(dict(t=f"({n}) {HZN.get(k,k)}",d=f"{p:.5f}",s='g'))
    used={(g[3][2],g[3][4]) for g in e['g'] if g[0]=='tl'}
    ref=[]
    for tf in ('D1','H4'):     # propulsion TLs on show at the entry, not used as grounds: drawn for reference
        for r in PT[tf]:
            if r[6]==v and r[0]<=te<r[1] and (not r[7] or r[7]>te) and (r[2],r[4]) not in used:
                n+=1; lns.append(dict(n=n,k='ptl',tf=tf,ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],te+180),br=r[7])); ref.append(f"({n}) 推進TL {tf} {f(r[2])}→{f(r[4])}{'（高値更新前）' if tl_conf(r,v)>te else ('（触れていない）')}")
                P['参考'].append(dict(t=f"({n}) {TFJ[tf]} 推進トレンドライン",d=f"{f(r[2])}→{f(r[4])}・{('高値' if v>0 else '安値')+'更新前' if tl_conf(r,v)>te else '触れていない'}",s='n'))
    cl=[]
    for tf,bk in (('H4',BACK['H4']),('H1',4*1440),('M15',2*1440)):   # correction TLs the rules looked at
        RR=[r for r in CT[tf] if r[6]==v and r[0]<=te and r[2]>=t0-bk and (r[1]>t0 or (r[7] and r[7]>=t0-240))]
        if tf=='M15':   # only the M15 line the trigger used: the first one broken after the touch
            bb=[r for r in RR if r[7] and t0-240<r[7]<=te]; RR=[min(bb,key=lambda r:r[7])] if bb else []
        for r in RR:
            if True:
                n+=1; lns.append(dict(n=n,k='ctl',tf=tf,ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],te+180),br=r[7])); cl.append(f"({n}) 調整TL {tf} {f(r[2])}→{f(r[4])}{'（抜けた '+f(r[7])+'）' if r[7] and r[7]<=te else '（まだ）'}")
                bk_=r[7] and r[7]<=te
                P['調整トレンドライン'].append(dict(t=f"({n}) {tf} 調整トレンドライン {'ブレイク' if bk_ else 'まだ抜けていない'}",d=(f(r[7]) if bk_ else f"{f(r[2])}→{f(r[4])}"),s='g' if bk_ else 'w'))
    desc=['根拠：'+' / '.join(desc)]+(['調整TL：'+' / '.join(cl)] if cl else [])+(['参考（根拠にしていない推進TL）：'+' / '.join(ref)] if ref else [])
    sg=stage(v,t0); h=h1now(v,t0,te)
    tags=[f"H4 の波：{sg}（押し {npull(v,t0)} 回）",f"きっかけ：{e['trig']}"]
    if h['up']: tags.append('懸念：H1 の' + ('切り上げ' if v<0 else '切り下げ'))
    # 12/25 (user): turn — the propulsion TL of the other side (H4 / D1, not H1) broken recently: a check, not a filter
    for tf,bk in (('H4',10*1440),('D1',30*1440),('H1',3*1440)):   # 12/25 2010 #7・#18: H1 too (H1-level turn)
        for r in PT[tf]:
            if r[6]==-v and r[7] and te-bk<=r[7]<=te:
                n+=1; lns.append(dict(n=n,k='ptl',tf=tf,ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],te+180),br=r[7]))
                P['転換'].append(dict(t=f"({n}) {TFJ[tf]} {'下降' if v>0 else '上昇'}トレンドライン {'上抜け' if v>0 else '割れ'}",d=f"{f(r[2])}→{f(r[4])}・{f(r[7])}",s='g'))
    if not P['転換']: P['転換'].append(dict(t='逆方向の推進トレンドライン割れなし',s='n'))
    AL=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
    done=any(a['v']==v and abs(a['te']-te)<=15 for a in AL)
    tr=e['trig'].replace('M15 ','').replace('TL抜け→','')
    P['きっかけ'].append(dict(t='M15 '+('ダブルボトム' if v>0 else 'ダブルトップ') if 'ダブル' in tr else 'M15 ダウ転換',d=f"入る {f(te)}",s='g'))
    P['H4 の波'].append(dict(t=sg,d=f"押し {npull(v,t0)} 回・エリアに触れた {f(t0)}"))
    # 12/25 #15 (user): where the entry sits on the daily wave — a tag, not a filter
    SD=DW['D1']['st']; kd=SK['D1'].searchsorted(t0,'right')-1; dtr=SD[kd][1] if kd>=0 else 0
    if dtr==v:
        while kd>0 and SD[kd-1][1]==v: kd-=1
        ds=SD[kd][0]; PD=DW['D1']['piv']; npd=sum(1 for r in PD[:PK['D1'].searchsorted(t0,'right')] if r[1]==-v and r[4]>ds)
        P0=[r for r in PD[:PK['D1'].searchsorted(ds,'right')] if r[1]==-v]; st0=P0[-1][3] if P0 else None
        jd=DJ.searchsorted(t0,'right')-1; i=MJ.searchsorted(t0,'right')-1
        run=(v*(float(Mc[i])-st0)/AD[jd]) if st0 is not None else None
        dsg='初め' if npd<=1 else ('伸び切り' if npd>=3 else '進んだ')
        P['日足の波']=[dict(t=dsg,d=f"押し {npd} 回"+(f"・始点から {run:.1f} ATR（日足）"+('・大きく進んだ' if run>=6 else '') if run is not None else ''),s='w' if (dsg!='初め' or (run or 0)>=6) else '')]
    else:
        P['日足の波']=[dict(t='日足は逆向き' if dtr==-v else '日足はトレンドなし',s='w')]
    if h['up']: P['懸念'].append(dict(t='H1 の'+('切り上げ' if v<0 else '切り下げ'),s='w'))
    for k_,nm_ in (('水平線','水平線なし'),('推進トレンドライン','推進トレンドラインなし'),('調整トレンドライン','調整トレンドラインなし')):
        if not P[k_]: P[k_].append(dict(t=nm_,s='n'))
    KN={'推進トレンドライン':'推進線','調整トレンドライン':'調整線'}
    pts=[dict(k=KN.get(k,k),c=c) for k,c in P.items() if c]
    for l in lns: l['t1']=max(l['t1'],te+5*1440)
    j=MJ.searchsorted(te,'right')-1
    q=(f"自動はここで{'買い' if v>0 else '売り'}に入る。{'。'.join(desc)}。{'・'.join(tags)}。"
       f"エリアに触れた {f(t0)} → 入る {f(te)}。入る／見送る（理由）を一言。線は押すと動かせます・新しく引いた線も残ります。")
    out.append(dict(pts=pts,when=f"入る {f(te)}",id=f"EURUSD-Q{t0}e{te}",t=int(te)+120,s=v,kind=f"目線と逆・{'2018' if t0>=A else ('2010' if t0>=21030000 else '2003-04')}（{'買' if v>0 else '売'}）",q=q,text=q,items=[],lns=lns,
        marks=[dict(t=int(t0),p=round(x,5),txt='エリアに触れた'),dict(t=int(te)-15,p=round(float(Mc[j]),5),txt='ここで入る')],
        ln=dict(ta=te,pa=0,tb=te,pb=0,t0=te,t1=te,br=0,pk='-',tf='H1',dow=True)))
p='review/data/check_EURUSD.json'; J=json.load(open(p)); J['look']=out; json.dump(J,open(p,'w'),ensure_ascii=False)
print(len(out)); [print(x['q'][:150]) for x in out[:4]]
