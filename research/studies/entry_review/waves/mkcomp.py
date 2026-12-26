# 12/26 (user: 「入れるかどうか迷った所を、入れたらこう・入れなかったらこう、で端的に」): compare items. Each candidate rule (off in v3)
# is run on its own; the places where its marks differ from v3 become items: v3 marks as the points, the rule's marks as 「案」.
import json, os, sys, subprocess, shutil, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths
OUT=paths.OUT; RV=os.environ.get('REVIEW_DATA', os.path.join(OUT, 'check_EURUSD.json'))
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d'); dh=lambda t: pd.Timestamp(t*60,unit='s').strftime('%m-%d %H:%M')
y=lambda t: pd.Timestamp(t*60,unit='s').year
HOLD=(2008,2015,2020); TFJ={'H4':'4時間足','H1':'1時間足'}
# name, TF, env, how many, one-line description
V=[('A','H1',{'DRM':'H1','DRMY':'0.2'},6,'ほぼ同じ安値（高値）を少しだけ更新した時（0.2 ATR 以内）、ダウの線は前のままにする'),
   ('B','H1',{'PFY':'0.5','PFYTF':'H1'},6,'1 本の足で高値と安値の両方を取るのは、どちらも前の点を少ししか超えない時はやめる'),
   ('C','H1',{'PFTF':'W1,D1,H4'},6,'1 時間足では、1 本の足で高値と安値の両方を取らない（直す前に戻す）'),
   ('D','H1',{'SB':'H1'},4,'1 本の足の中だけの押しは、波にしない'),
   ('E','H4',{'RV':'H4','RVD':'0.3'},int(os.environ.get('MKC_N','5')),'押しの中で反対の目線が 3 まで行き、ダウの線の近くまで来たら、そこから数え直す'),
   ('F','H4',{'PK':'W1:1.9,D1:1.9,H4:1.8,H1:1.9'},5,'4 時間足のダウを少し細かく取る（1.9 → 1.8 ATR）')]
AB={'A':'ダブルボトム','B':'1本の2点 少し','C':'1本の2点 なし','D':'1本の押し なし','E':'調整で数え直す','F':'4H 細かく'}
GAP={'H1':3*1440,'H4':12*1440}; PRE={'H1':3*1440,'H4':14*1440}; POST={'H1':1.5*1440,'H4':6*1440}
key=lambda m:(m['t'],m['vw'],m['txt'])
# windows already answered (any DWV / DWN item)
ans=[]
for f in sorted(os.listdir(paths.RES)):
    if f.startswith('chk_') and f.endswith('.json') and not f.startswith('chk_dwc'):
        for it in json.load(open(os.path.join(paths.RES,f))).get('look',[]):
            if it.get('marks'): ans.append((it['ln']['tf'] if 'ln' in it else '', min(m['t'] for m in it['marks']), it['t']))
ONLY=os.environ.get('MKC_ONLY'); INANS=os.environ.get('MKC_ANS')=='1'; ODD=os.environ.get('MKC_ODD')
look=[]
for nm,tf,env,N,desc in V:
    if ONLY and nm not in ONLY: continue
    vd=os.path.join(OUT,'var_'+nm); os.makedirs(vd,exist_ok=True)
    for t in ('W1','D1','H4','H1'): shutil.copy(os.path.join(OUT,f'vwave_{t}.json'),vd)
    subprocess.run([sys.executable,'vwave.py'],env={**os.environ,**env,'TF':tf,'WAVE_OUT':vd},capture_output=True,check=True)
    B=[m for m in json.load(open(os.path.join(OUT,f'vwave_{tf}.json'))) if '途中' not in m['txt']]
    A=[m for m in json.load(open(os.path.join(vd,f'vwave_{tf}.json'))) if '途中' not in m['txt']]
    kb={key(m) for m in B}; ka={key(m) for m in A}
    ch=sorted({m['t'] for m in A if key(m) not in kb}|{m['t'] for m in B if key(m) not in ka})
    cl=[]
    for t in ch:
        if cl and t-cl[-1][-1]<=GAP[tf]: cl[-1].append(t)
        else: cl.append([t])
    inside=lambda c: any(a_tf==tf and a<=c[-1] and c[0]<=b for a_tf,a,b in ans)
    cl=[c for c in cl if y(c[0]) not in HOLD and y(c[-1]) not in HOLD]
    if INANS: cA=[c for c in cl if inside(c)]; cl=[c for c in cl if not any(a_tf==tf and a<=c[-1]+POST[tf] and c[0]-PRE[tf]<=b for a_tf,a,b in ans)]
    else: cA=[]; cl=[c for c in cl if not any(a_tf==tf and a<=c[-1]+POST[tf] and c[0]-PRE[tf]<=b for a_tf,a,b in ans)]
    if ODD: cl=[c for c in cl if y(c[0])%2==1]
    cl.sort(key=lambda c:-len(c))
    ev=[c for c in cl if y(c[0])%2==0]; od=[c for c in cl if y(c[0])%2]; pick=[]
    while len(pick)<N and (ev or od):
        for g in (ev,od):
            if g and len(pick)<N: pick.append(g.pop(0))
    pick=cA+pick
    print(nm, tf, '変わる所', len(cl), '件 / 変わる印', len(ch))
    print('  答え済みの所', len(cA))
    for c in sorted(pick):
        # 12/26 (user: 「差分のとこだけ、その起点からのダウカウントの所だけ」): per view, from the 起点 the differing count starts at to its last differing point
        for v in (1,-1):
            dB=[m for m in B if m['vw']==v and c[0]<=m['t']<=c[-1] and key(m) not in ka]; dA=[m for m in A if m['vw']==v and c[0]<=m['t']<=c[-1] and key(m) not in kb]
            if not dB and not dA: continue
            t0=min(m['t'] for m in dB+dA); t1=max(m['t'] for m in dB+dA)
            nx=[m['t'] for m in A if m['vw']==v and m['txt']=='起点' and t0<=m['t']<=t0+3*GAP[tf]]
            if nx: t1=max(t1, min(nx)); nx2=[m['t'] for m in A if m['vw']==v and m['t']>min(nx)][:2]; t1=max([t1]+nx2)   # show the 案's new 起点 and its first points
            st=[m['t'] for m in B if m['vw']==v and m['txt']=='起点' and m['t']<t0] or [m['t'] for m in A if m['vw']==v and m['txt']=='起点' and m['t']<t0]
            if not st: print('    skip 起点なし', dh(t0), v); continue
            s0=max(st)
            if t0-s0 > 30*GAP[tf]: print('    skip 遠い', dh(t0)); continue
            ms=[m for m in B if m['vw']==v and s0<=m['t']<=t1]; gh=[dict(t=m['t'],p=m['p'],txt=m['txt'],vw=v,d=int(key(m) not in kb)) for m in A if m['vw']==v and s0<=m['t']<=t1]
            if not ms or not gh: print('    skip 点なし', dh(t0), v, len(ms), len(gh)); continue
            pad={'H1':360,'H4':1440}[tf]; vj='買い' if v>0 else '売り'
            dif=f"{dh(t0)}" + (f"〜{dh(t1)}" if t1!=t0 else '')
            q=f"【案{nm}】{desc}"
            look.append({'id':f'EURUSD-DWC{nm}-{tf}-{d(s0)}-{"B" if v>0 else "S"}','t':int(t1+pad),'s':v,'when':d(s0),'kind':f'{TFJ[tf]}（比べる{nm}）','q':q,'text':'今の数えと案の比較','items':[],
              'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':v} for m in ms],'ghost':gh,'ghostTag':'案','dif':[t0,t1],'chg':[{'t':m['t'],'p':m['p']} for m in ms if key(m) not in ka],'lns':[],
              'pts':[{'k':'案1','c':[{'t':'今の数え'}]},{'k':'案2','c':[{'t':desc,'s':'w'}]},{'k':'違う所','c':[{'t':dif}]}],'abName':AB[nm],
              'ln':{'ta':int(t1+pad),'pa':0,'tb':int(t1+pad),'pb':0,'t0':int(t1+pad),'t1':int(t1+pad),'br':0,'pk':'-','tf':tf,'dow':True,'span':max(2,int((t1+pad-s0)//1440)+2)}})
            print('  ', nm, vj, d(s0), '違う', dif, '今', len(ms), '案', len(gh))
c=json.load(open(RV)) if os.path.exists(RV) else {}; c['look']=look; c['at']='2026-12-26'
json.dump(c,open(RV,'w'),ensure_ascii=False); print(len(look))
