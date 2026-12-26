# 12/26 (user): rules rebuilt from every comment; open only the places that need a check.
import json, pandas as pd, os, subprocess
SP='/tmp/claude-0/s/784052288241/scratchpad'
def jm(y,mo=1,da=1): return int((pd.Timestamp(y,mo,da)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
def d(t): return pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
short=lambda s: '↓転換' if s.startswith('下降に転換') else '↑転換' if s.startswith('上昇に転換') else '割れ（数え直さない）' if s.startswith('押し安値を割った（') or s.startswith('戻り高値を超えた（') else 'レンジ気味？（要検討）' if 'レンジ' in s else '下降に確定' if s.startswith('下降に確定') else '上昇に確定' if s.startswith('上昇に確定') else s
C=[  # tf, start, end, question
 ('W1',jm(2009,6,1),jm(2011,9,1),'週足 2009〜2011：コメントどおりリセットした。2009-11 の高値（前の 4）を起点にして、2010-06 の安値までを下げの 1 波にした。「4 を 1 波に数え直す」はこの形で良いか（高値までの上げを 1 波にする意味なら教えてください）'),
 ('W1',jm(2021,6,1),jm(2022,12,1),'週足 2021〜2022：あなたの 5・6（2022-05）になるように、①確定のすぐ後の小さい上げ下げは数えない（割れた所を 1 ATR 以上超えるまで）②調整は 20MA の 0.7 ATR 以内まで（前は 0.3）にした。ただ②で 2022-07・08 の上げ下げも 7・8 になり、9 月の安値が 9 になった。あなたは 9 月を 7 にしていたので、7・8 を数えない方が良いか'),
 ('D1',jm(2010,6,1),jm(2010,11,15),'日足 2010：あなたの点は買い目線（6/21・6/29 を 1・2、10/20 を 4）。自動は今のところどちらの目線でもない数え方。買い目線の数えを別に作るとき、この点を答えにして良いか'),
 ('H4',jm(2005,2,1),jm(2005,3,20),'4時間足 2005-02〜03：「起点から数える」を 4H にも入れた（転換の前の上げ下げも 1・2）。続いている間は 5 を超えても数える。2/16 の小さい上げ下げはまだ数えてしまう。あなたの 1〜5（2/10〜2/24）にどれだけ近いか'),
 ('D1',jm(2018,9,1),jm(2019,3,1),'日足 2018-09〜2019-02（初めて見る所）：今の日足の決まりで細かすぎ・粗すぎがないか'),
 ('H4',jm(2013,4,1),jm(2013,5,10),'4時間足 2013-04（初めて見る所）：今の 4H の決まりで、数えが自然か'),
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
    look.append({'id':f'EURUSD-DWC-{tf}-{d(a)}-2','t':b,'s':1,'when':d(a),'kind':{'W1':'週足','D1':'日足','H4':'4時間足'}[tf]+'の確認','q':q,'text':'波の数えの確認','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':short(m['txt'])} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],'band':{'end':b,'rows':rows},'aims':aims,
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-a)//1440+3}})
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(look),[x['id'] for x in look])
