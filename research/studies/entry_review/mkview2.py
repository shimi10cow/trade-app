# 12/26 (user): show counts only from their start — each view's marks begin at its 起点 inside the item (no 7 / 13 out of nowhere).
# Items: what is still open from the comments, plus new examples.
import json, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'
jm=lambda s: int((pd.Timestamp(s)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
TFJ={'W1':'週足','D1':'日足','H4':'4時間足'}
Q0='ダウの点で、買い目線（赤）と売り目線（青）を別々に数えた（どちらも起点から）。違う点は動かす・消す・足す。片方の目線だけで付けるならそれだけで良い。迷う所は「わからない」と書いてくれれば、そこは決まりに使わない'
C=[('W1','2009-06-01','2014-12-20','確認','週足 2009〜2014 の売り目線：前は途中からだったので出していなかった。起点から数えるとこうなる。合っているか'),
   ('D1','2006-10-01','2007-07-31','確認','日足 2006-12〜2007-03 の買い目線：日足 2023 の答え（10/24 の小さい上げは 3 波の途中）に合わせて「3 波は 1 波の終わりを 0.9 ATR 以上超えるまで続く」にした。そのせいで、前に「全部合ってる」だった 3（3/22）が後ろへずれた。どちらが良いか'),
   ('D1','2011-04-20','2011-09-15','確認','日足 2011-05〜08 の売り目線：上と同じ決まりで、前に合っていた 3（7/12）がずれた。どちらが良いか'),
   ('D1','2021-05-01','2021-12-01','新しい例',Q0),
   ('W1','2016-01-01','2018-06-01','新しい例',Q0),
   ('D1','2009-03-01','2009-09-15','新しい例',Q0),('D1','2014-04-15','2014-12-31','新しい例',Q0),('D1','2018-01-01','2018-07-15','新しい例',Q0),('D1','2025-01-01','2025-07-31','新しい例',Q0),
   ('H4','2006-05-01','2006-06-05','新しい例',Q0),('H4','2013-09-01','2013-10-05','新しい例',Q0),('H4','2017-07-01','2017-08-05','新しい例',Q0),('H4','2022-03-01','2022-04-05','新しい例',Q0)]
MK={tf:json.load(open(f'{SP}/long20/vwave_{tf}.json')) for tf in ('W1','D1','H4')}
look=[]
for tf,a0,b0,kind,q in C:
    a,b=jm(a0),jm(b0); ms=[]
    for v in (1,-1):
        mv=[m for m in MK[tf] if m['vw']==v and a<=m['t']<=b and not m['txt'].endswith('（途中）')]
        i=next((k for k,m in enumerate(mv) if m['txt']=='起点'),None)
        if i is not None: ms+=mv[i:]
    ms.sort(key=lambda m:m['t'])
    if not ms: continue
    s=min(m['t'] for m in ms); q=f"【{TFJ[tf]} {d(s)}〜{d(b)}・{kind}】{q}"
    look.append({'id':f'EURUSD-DWV3-{tf}-{d(s)}','t':b,'s':1,'when':d(s),'kind':f'{TFJ[tf]}（{kind}）','q':q,'text':'買い目線・売り目線の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':m['vw']} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-s)//1440+6}})
    print(tf, d(s), d(b), len(ms), ' '.join(f"{d(m['t'])[2:]}{'買' if m['vw']>0 else '売'}{m['txt']}" for m in ms)[:230])
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(look))
