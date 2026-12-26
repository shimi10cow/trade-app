import json, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'
d=json.load(open(f'{SP}/long20/dwave.json')); M=d['marks']; T=d['trends']
HOLD={2008,2015,2020}
def jm(y,mo=1,da=1): return int((pd.Timestamp(y,mo,da)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
def ds(t): return (pd.Timestamp(t*60,unit='s')).strftime('%m-%d')
short=lambda s: '割れ（数え直さない）' if s.startswith('押し安値を割った（') or s.startswith('戻り高値を超えた（') else '高値更新→続けて数える' if s.startswith('押し安値を割ったが') else '安値更新→続けて数える' if s.startswith('戻り高値を超えたが') else '下降に確定' if s.startswith('下降に確定') else '上昇に確定' if s.startswith('上昇に確定') else s
look=[]
last=M[-1]['t']
for y in range(2003,2027):
    if y in HOLD: continue
    a,b=jm(y),jm(y+1)
    ms=[m for m in M if a<=m['t']<b]
    if not ms: continue
    # trend in force at start of year
    tr=[x for x in T if x['t']<=a]; cur=tr[-1] if tr else T[0]
    rows=[]
    head=f"{y} 年の始め：日足 {'上昇' if cur['side']>0 else '下降'}（起点 {pd.Timestamp(cur['ot']*60,unit='s').strftime('%Y-%m-%d')} {cur['op']:.5f}）"
    for m in ms: rows.append({'t':f"{ds(m['t'])}　{m['p']:.5f}　{m['txt']}",'s':'w' if m['txt'][0].isdigit() else 'b'})
    t=min(jm(y,12,31)+23*60,last+1440*3)   # 12/26: stop at year end so a held-out next year is never shown
    look.append({'id':f'EURUSD-DW{y}','t':t,'s':1,'when':f'{y}','kind':'日足の波 '+str(y),
      'q':f'【日足の波 {y}】自動で数えた日足の波の番号。番号・起点・数え直しが合っているか見てください。',
      'text':'日足の波の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':short(m['txt'])} for m in ms],
      'lns':[],
      'pts':[{'k':'質問','c':[{'t':f'【日足の波 {y}】番号・起点・数え直しが合っているか。違う所は「番号が違う：」などで日付と正しい番号を書いてください','s':'w'}]},
             {'k':'決まり','c':[{'t':'起点＝トレンドが始まった所。新しい高値（下降は安値）をつけるたびに 1 つの推進波が終わる。押しが日足の20MA 付近（0.3 ATR 以内）まで来て、高値から 3 本以上かかった時だけ調整の波として数える（小さい押しは数えない）','s':'g'},
                           {'t':'押し安値を終値で割っても、戻り高値をつけてもう一度安値を更新するまでは数え直さない。その前に高値を更新したら続けて数える（12/26 の決まり）','s':'g'}]},
             {'k':'この年','c':[{'t':head,'s':'g'}]+rows}],
      'ln':{'ta':t,'pa':0,'tb':t,'pb':0,'t0':t,'t1':t,'br':0,'pk':'-','tf':'D1','dow':True,'span':(t-jm(y,1,1))//1440+8}})
dW=json.load(open(f'{SP}/long20/dwave_W1.json')); MW=dW['marks']; TW=dW['trends']
wl=[]
for y0,y1 in [(2003,2007),(2009,2014),(2016,2019),(2021,2026)]:
    a,b=jm(y0),jm(y1+1); ms=[m for m in MW if a<=m['t']<b]
    t=min(jm(y1,12,31)+23*60,last+1440*7)
    rows=[{'t':f"{pd.Timestamp(m['t']*60,unit='s').strftime('%Y-%m-%d')}　{m['p']:.5f}　{m['txt']}",'s':'w' if m['txt'][0].isdigit() else 'b'} for m in ms]
    tr=[x for x in TW if x['t']<=a]; cur=tr[-1] if tr else TW[0]
    head=(f"{y0} 年の始め：週足 {'上昇' if cur['side']>0 else '下降'}（起点 {pd.Timestamp(cur['ot']*60,unit='s').strftime('%Y-%m-%d')} {cur['op']:.5f}）" if tr else 'データの始め（2003-05）から最初のトレンドが決まるまでは数えていない')
    wl.append({'id':f'EURUSD-DWW{y0}_{y1}','t':t,'s':1,'when':f'{y0}〜{y1}','kind':f'週足の波 {y0}〜{y1}',
      'q':f'【週足の波 {y0}〜{y1}】自動で数えた週足の波の番号。番号・起点・数え直しが合っているか見てください。','text':'週足の波の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':short(m['txt'])} for m in ms],'lns':[],
      'pts':[{'k':'質問','c':[{'t':f'【週足の波 {y0}〜{y1}】番号・起点・数え直しが合っているか。違う所は点を動かす・消す・足すで直して、ボタンで理由を','s':'w'}]},
             {'k':'決まり','c':[{'t':'日足と同じ数え方を週足の足で：山谷は週足の 1.9 ATR7。押しが週足の20MA の 0.3 ATR 以内まで来て、高値から 3 本以上かかった時だけ調整の波として数える','s':'g'},
                           {'t':'押し安値を終値で割っても、戻り高値をつけてもう一度安値を更新するまでは数え直さない（12/26 の決まり）','s':'g'}]},
             {'k':'この期間','c':[{'t':head,'s':'g'}]+rows}],
      'ln':{'ta':t,'pa':0,'tb':t,'pb':0,'t0':t,'t1':t,'br':0,'pk':'-','tf':'W1','dow':True,'span':(t-jm(y0,1,1))//1440+20}})
look=wl+look
# 12/26 (user): the count as it could be known then, as bands under the chart (weekly on top, daily below)
WS={tf:json.load(open(f'{SP}/long20/wstate_{tf}.json')) for tf in ('W1','D1')}
def segs(tf,a,b):
    S=WS[tf]; out=[]
    for i,x in enumerate(S):
        nxt=S[i+1][0] if i+1<len(S) else b
        if nxt<=a or x[0]>=b: continue
        out.append([max(x[0],a)]+x[1:])
    return out
TFJ={'W1':'週足','D1':'日足'}
for it in look:
    a=jm(int(it['when'][:4]),1,1); b=it['t']
    tfs=['W1'] if it['ln']['tf']=='W1' else ['W1','D1']
    it['band']={'end':b,'rows':[{'tf':tf,'name':TFJ[tf],'segs':segs(tf,a,b)} for tf in tfs]}
    rows=[]
    for tf in tfs:
        for x in segs(tf,a,b): rows.append({'t':f"{TFJ[tf]}　{pd.Timestamp(x[0]*60,unit='s').strftime('%Y-%m-%d')}　{x[2]}",'s':'b' if x[3]=='b' else 'g'})
    it['pts'].append({'k':'その時の数え','c':[{'t':'チャートの下の帯：その足が閉じた時に分かっていた数え（後から動く山谷は使っていない）。仮＝押し安値（戻り高値）を割ったがまだ確定していない間。日付はその数えに変わった足','s':'w'}]+rows})
for it in look: it['pts']=[it['pts'][0]]
c=json.load(open(f'{SP}/review/data/check_EURUSD.json'))
import os
if not os.path.exists(f'{SP}/long20/look_before_dw.json'): json.dump(c['look'],open(f'{SP}/long20/look_before_dw.json','w'),ensure_ascii=False)
c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False)
print(len(look),[x['id'] for x in look][:3], sum(len(x['marks']) for x in look))
