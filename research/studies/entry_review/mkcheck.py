# 12/26 (user): rules rebuilt from every comment; open only the places that need a check.
import json, pandas as pd, os, subprocess
SP='/tmp/claude-0/s/784052288241/scratchpad'
def jm(y,mo=1,da=1): return int((pd.Timestamp(y,mo,da)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
def d(t): return pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
short=lambda s: '↓転換' if s.startswith('下降に転換') else '↑転換' if s.startswith('上昇に転換') else '割れ（数え直さない）' if s.startswith('押し安値を割った（') or s.startswith('戻り高値を超えた（') else 'レンジ気味？（要検討）' if 'レンジ' in s else '下降に確定' if s.startswith('下降に確定') else '上昇に確定' if s.startswith('上昇に確定') else s
C=[  # tf, start, end, question
 ('W1',jm(2005,9,1),jm(2007,3,1),'週足 2005-11〜：「起点から数える」決まりで、2006-01・02 の小さい上げ下げが 1・2 になり、前の 1・2 が 3・4 になった。前は「全部合ってる」だったので、どちらが良いか'),
 ('W1',jm(2009,6,1),jm(2011,7,1),'週足 2009-10〜2010-06：戻り高値を超えた後に高値（4）をつけ、そのまま安値更新した所。「レンジ気味（要検討）」とだけ印を付けた。ここをどう数えるか'),
 ('W1',jm(2018,6,1),jm(2020,1,1),'週足 2018-08〜：「3 波は 1 波の終わりを 1 ATR 以上超えるまで終わらない」決まりで、3 波が 2019-05 まで続き、その後 4〜7 になった。この続きの数え方で良いか'),
 ('W1',jm(2021,1,1),jm(2023,1,1),'週足 2021〜2022：調整の本数を 3 本から 2 本にした（2017 の 1・2 を拾うため）。そのせいで 2022-01・02 に 5・6 が増えた。合っているか'),
 ('D1',jm(2004,12,1),jm(2005,6,1),'日足 2004-12〜2005-05：日足は「日足のダウですぐ転換」＋「山谷を少し細かく（1.5 ATR7）」にした。前にあなたが付けた 1・2（01-07・01-12 など）に近くなったか'),
 ('D1',jm(2010,6,1),jm(2010,11,15),'日足 2010-06〜11：同じ決まりで数え直した。8 月の安値から新しい上昇（あなたの 1・2）に近いか'),
 ('D1',jm(2013,2,1),jm(2013,8,1),'日足 2013-02〜07（初めて見る所）：同じ決まりで、細かすぎ・粗すぎがないか'),
 ('H4',jm(2005,2,1),jm(2005,3,20),'4時間足 2005-02〜03：日足の上げ（2005-02-08 から）の中の 4H の波。4H のダウで細かく数えている。日足より一段細かい見方として良いか'),
 ('H4',jm(2010,8,15),jm(2010,9,20),'4時間足 2010-08〜09：日足の新しい上昇の始まりを 4H で見た所。4H の 1・2・3 の付け方で良いか'),
]
MK={'W1':json.load(open(f'{SP}/long20/dwave_W1.json'))['marks'],'D1':json.load(open(f'{SP}/long20/dwave.json'))['marks'],'H4':json.load(open(f'{SP}/long20/dwave_H4.json'))['marks']}
WS={'W1':json.load(open(f'{SP}/long20/wstate_W1_aim.json')),'D1':json.load(open(f'{SP}/long20/wstate_D1_aim.json'))}
AP={'W1':json.load(open(f'{SP}/long20/aimpts_W1.json')),'D1':json.load(open(f'{SP}/long20/aimpts_D1.json'))}
H=[[a,b] for tf,a,b,q in C if tf=='H4']; json.dump(H,open(f'{SP}/long20/win_H4c.json','w'))
env=dict(os.environ,TF='H4',WIN=f'{SP}/long20/win_H4c.json',WOUT=f'{SP}/long20/wstate_H4_win.json')
subprocess.run(['python3','wstate.py'],env=env,cwd=f'{SP}/long20',stdout=subprocess.DEVNULL,check=True)
subprocess.run(['python3','aim.py'],env=dict(env,WOUT=''),cwd=f'{SP}/long20',stdout=subprocess.DEVNULL,check=True)
HS=json.load(open(f'{SP}/long20/wstate_H4_win_aim.json')); HP=json.load(open(f'{SP}/long20/aimpts_H4_win.json'))
def segs(S,a,b):
    out=[]
    for i,x in enumerate(S):
        nxt=S[i+1][0] if i+1<len(S) else b
        if nxt<=a or x[0]>=b: continue
        out.append([max(x[0],a)]+x[1:])
    return out
look=[]; k4=0
for tf,a,b,q in C:
    rows=[{'tf':'W1','name':'週足','segs':segs(WS['W1'],a,b)}]
    if tf!='W1': rows.append({'tf':'D1','name':'日足','segs':segs(WS['D1'],a,b)})
    if tf=='H4': rows.append({'tf':'H4','name':'4H','segs':HS[k4]}); aims=HP[k4]; k4+=1
    else: aims=[x for x in AP[tf] if a<=x['t']<=b]
    aims=[dict(x,txt=x['txt'].replace('買 ','').replace('売 ','').replace('波狙い','狙').replace('（ダウ）','')) for x in aims if '逆張り' not in x['txt']]   # 12/26: keep it light
    ms=[m for m in MK[tf] if a<=m['t']<=b]
    look.append({'id':f'EURUSD-DWC-{tf}-{d(a)}','t':b,'s':1,'when':d(a),'kind':{'W1':'週足','D1':'日足','H4':'4時間足'}[tf]+'の確認','q':q,'text':'波の数えの確認','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':short(m['txt'])} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],'band':{'end':b,'rows':rows},'aims':aims,
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-a)//1440+3}})
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(look),[x['id'] for x in look])
