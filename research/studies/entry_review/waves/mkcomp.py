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
   ('E','H4',{'RV':'H4','RVD':'0.3'},5,'押しの中で反対の目線が 3 まで行き、ダウの線の近くまで来たら、そこから数え直す'),
   ('F','H4',{'PK':'W1:1.9,D1:1.9,H4:1.8,H1:1.9'},5,'4 時間足のダウを少し細かく取る（1.9 → 1.8 ATR）')]
GAP={'H1':3*1440,'H4':12*1440}; PRE={'H1':3*1440,'H4':14*1440}; POST={'H1':1.5*1440,'H4':6*1440}
key=lambda m:(m['t'],m['vw'],m['txt'])
# windows already answered (any DWV / DWN item)
ans=[]
for f in sorted(os.listdir(paths.RES)):
    if f.startswith('chk_') and f.endswith('.json') and not f.startswith('chk_dwc'):
        for it in json.load(open(os.path.join(paths.RES,f))).get('look',[]):
            if it.get('marks'): ans.append((it['ln']['tf'] if 'ln' in it else '', min(m['t'] for m in it['marks']), it['t']))
look=[]
for nm,tf,env,N,desc in V:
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
    cl=[c for c in cl if y(c[0]) not in HOLD and y(c[-1]) not in HOLD and not any(a_tf==tf and a<=c[-1]+POST[tf] and c[0]-PRE[tf]<=b for a_tf,a,b in ans)]
    cl.sort(key=lambda c:-len(c))
    ev=[c for c in cl if y(c[0])%2==0]; od=[c for c in cl if y(c[0])%2]; pick=[]
    while len(pick)<N and (ev or od):
        for g in (ev,od):
            if g and len(pick)<N: pick.append(g.pop(0))
    print(nm, tf, '変わる所', len(cl), '件 / 変わる印', len(ch))
    for c in sorted(pick):
        a=int(c[0]-PRE[tf]); b=int(c[-1]+POST[tf]); ms=[]
        for v in (1,-1):
            mv=[m for m in B if m['vw']==v and a<=m['t']<=b]
            i=next((k for k,m in enumerate(mv) if m['txt']=='起点'),None)
            if i is not None: ms+=mv[i:]
        if not ms: continue
        s=min(m['t'] for m in ms)
        if c[-1] < s or not any(s<=t<=b for t in c): continue
        gh=[]   # 12/26 (user: 濃い＝今・薄い＝案): the rule's whole count, each view from its first 起点 in the window
        for v in (1,-1):
            mv=[m for m in A if m['vw']==v and s<=m['t']<=b]
            i=next((k for k,m in enumerate(mv) if m['txt']=='起点'),None)
            if i is not None: gh+=[dict(t=m['t'],p=m['p'],txt=m['txt'],vw=m['vw']) for m in mv[i:]]
        q=f"【案{nm}】{desc}\n丸＝今の数え。点線の「案」＝入れた場合（× は案では消える点）。\n見る所：{dh(c[0])}" + (f"〜{dh(c[-1])}" if c[-1]!=c[0] else '')
        look.append({'id':f'EURUSD-DWC{nm}-{tf}-{d(s)}','t':b,'s':1,'when':d(s),'kind':f'{TFJ[tf]}（案{nm}）','q':q,'text':'今の数えと案の比較','items':[],
          'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':m['vw']} for m in sorted(ms,key=lambda m:m['t'])],'ghost':gh,'ghostTag':'案','lns':[],
          'pts':[{'k':'案'+nm,'c':[{'t':desc,'s':'w'}]},{'k':'見方','c':[{'t':'濃い色＝今の数え ／ 薄い色「案」＝入れた場合'}]},{'k':'違う所','c':[{'t':dh(c[0])+(f"〜{dh(c[-1])}" if c[-1]!=c[0] else '')}]},{'k':'答え','c':[{'t':'どちらが自然か、下のボタンで'}]}],'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-s)//1440+2}})
        print('  ', d(s), dh(c[0]), len(c), '案:', ' '.join(f"{dh(g['t'])}{'買' if g['vw']>0 else '売'}{g['txt'] or '×'}" for g in gh)[:200])
c=json.load(open(RV)) if os.path.exists(RV) else {}; c['look']=look; c['at']='2026-12-26'
json.dump(c,open(RV,'w'),ensure_ascii=False); print(len(look))
