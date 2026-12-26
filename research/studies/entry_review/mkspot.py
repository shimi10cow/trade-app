# 12/26 (user): show only the places worth asking, for each of W1 / D1 / H4. Bands: higher timeframes + this one, as known then.
import json, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'
exec(open(f'{SP}/long20/mkdw.py').read().split('look=[]')[0])   # jm, short, HOLD
P=json.load(open(f'{SP}/long20/spots.json'))
MK={'W1':json.load(open(f'{SP}/long20/dwave_W1.json'))['marks'],'D1':json.load(open(f'{SP}/long20/dwave.json'))['marks'],'H4':json.load(open(f'{SP}/long20/dwave_H4.json'))['marks']}
WS={'W1':json.load(open(f'{SP}/long20/wstate_W1_aim.json')),'D1':json.load(open(f'{SP}/long20/wstate_D1_aim.json'))}
H4W=json.load(open(f'{SP}/long20/wstate_H4_win_aim.json'))
AP={'W1':json.load(open(f'{SP}/long20/aimpts_W1.json')),'D1':json.load(open(f'{SP}/long20/aimpts_D1.json'))}; APW=json.load(open(f'{SP}/long20/aimpts_H4_win.json'))
TFJ={'W1':'週足','D1':'日足','H4':'4時間足'}
def segs(S,a,b):
    out=[]
    for i,x in enumerate(S):
        nxt=S[i+1][0] if i+1<len(S) else b
        if nxt<=a or x[0]>=b: continue
        out.append([max(x[0],a)]+x[1:])
    return out
def d(t): return pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
look=[]
for tf in ('W1','D1','H4'):
    for k,c in enumerate(P[tf]):
        a,b=c['a'],c['b']; ms=[m for m in MK[tf] if a<=m['t']<=b]
        side='押し安値を割った' if c['up'] else '戻り高値を超えた'
        if c['kind']=='cont': q=f"{TFJ[tf]} {d(c['brk'])}：{side}が、確定する前に{'高値' if c['up'] else '安値'}を更新したので数え直さずに続けて数えた。この数えで合っているか"
        elif c['kind']=='dow': q=f"{TFJ[tf]} {d(c['brk'])}：4時間足のダウで{'下降' if c['up'] else '上昇'}に転換した所。転換の前の波と、転換後の 1・2・3 の付け方が合っているか"
        else: q=f"{TFJ[tf]} {d(c['brk'])}：{side}後、{d(c['res'])} に{'下降' if c['up'] else '上昇'}に確定（仮の間 {int(c['days'])} 日）。仮の間の数え（帯のオレンジ）と、確定後の 1・2・3 の付け方が合っているか"
        rows=[{'tf':'W1','name':'週足','segs':segs(WS['W1'],a,b)}]
        if tf in ('D1','H4'): rows.append({'tf':'D1','name':'日足','segs':segs(WS['D1'],a,b)})
        if tf=='H4': rows.append({'tf':'H4','name':'4H','segs':segs(H4W[k],a,b)})
        look.append({'id':f"EURUSD-DW{tf}-{d(c['brk'])}-b",'t':b,'s':1 if c['up'] else -1,'when':d(c['brk']),'kind':f"{TFJ[tf]}の波（{'続けて数えた' if c['kind']=='cont' else 'ダウ転換' if c['kind']=='dow' else '数え直した'}）",
          'q':q,'text':TFJ[tf]+'の波の数え','items':[],'marks':[{'t':m['t'],'p':m['p'],'txt':short(m['txt'])} for m in ms],'lns':[],
          'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],'band':{'end':b,'rows':rows},
          'aims':[x for x in (APW[k] if tf=='H4' else AP[tf]) if a<=x['t']<=b],
          'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-a)//1440+3}})
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False)
print(len(look),[x['id'] for x in look][:4])
