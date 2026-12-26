# 12/26 (user): buy view (red) and sell view (blue) counts on the places the user corrected, plus new examples
import json, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'
def jm(y,mo=1,da=1): return int((pd.Timestamp(y,mo,da)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
def d(t): return pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
TFJ={'W1':'週足','D1':'日足','H4':'4時間足'}
C=[('W1',jm(2009,6,1),jm(2011,9,1),'直した所'),('W1',jm(2016,11,1),jm(2018,4,1),'直した所'),('W1',jm(2018,6,1),jm(2019,12,30),'直した所'),
   ('W1',jm(2021,6,1),jm(2022,12,1),'直した所'),('W1',jm(2022,9,1),jm(2024,12,31),'直した所'),
   ('D1',jm(2004,12,1),jm(2005,6,1),'直した所'),('D1',jm(2006,8,15),jm(2007,3,25),'直した所'),('D1',jm(2010,6,1),jm(2010,11,15),'直した所'),
   ('H4',jm(2005,2,1),jm(2005,3,20),'直した所'),
   ('W1',jm(2011,4,1),jm(2014,12,20),'新しい例'),('D1',jm(2012,8,1),jm(2013,1,20),'新しい例'),('D1',jm(2019,5,1),jm(2019,11,30),'新しい例'),
   ('H4',jm(2016,10,15),jm(2016,11,25),'新しい例'),('H4',jm(2021,3,1),jm(2021,4,10),'新しい例')]
MK={tf:json.load(open(f'{SP}/long20/vwave_{tf}.json')) for tf in ('W1','D1','H4')}
look=[]
for tf,a,b,kind in C:
    q=f"【{TFJ[tf]} {d(a)}〜{d(b)}・{kind}】ダウの点で、買い目線（赤）と売り目線（青）を別々に数えた。違う点は動かす・消す・足す（足す時は「買い目線／売り目線」のボタンで色を選ぶ）。片方の目線だけで付けるならそれだけで良い"
    ms=[m for m in MK[tf] if a<=m['t']<=b and not m['txt'].endswith('（途中）')]
    look.append({'id':f'EURUSD-DWV-{tf}-{d(a)}','t':b,'s':1,'when':d(a),'kind':f'{TFJ[tf]}（{kind}）','q':q,'text':'買い目線・売り目線の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':m['vw']} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-a)//1440+3}})
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(look))
