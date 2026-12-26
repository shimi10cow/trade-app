# 12/26 (user): show counts only from their start — each view's marks begin at its 起点 inside the item (no 7 / 13 out of nowhere).
# Items: what is still open from the comments, plus new examples.
import json, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'
jm=lambda s: int((pd.Timestamp(s)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
TFJ={'W1':'週足','D1':'日足','H4':'4時間足'}
Q0='ダウの点で、買い目線（赤）と売り目線（青）を別々に数えた（どちらも起点から）。違う点は動かす・消す・足す。片方の目線だけで付けるならそれだけで良い。迷う所は「わからない」と書いてくれれば、そこは決まりに使わない'
C=[('W1','2022-07-01','2026-12-01','確認','売り目線 2023-24：あなたは「2 の高値を超えたらリセット」で、2024-09 を起点にした。これを決まりにすると、他の所で起点が増えすぎる（週足の点が 1 から 22 個増える）。2 を超えたら必ずリセットか、それとも「2 を超えて、しかも長く（何か月も）戻っていない時だけ」か'),
   ('D1','2004-12-01','2005-06-01','確認','日足 2005：①売り 1・2（1/7・1/12）はダウの山谷より細かいので、今は付かない。日足でここまで細かく見るか ②「ダブルボトムは 3 波が出て 1 波が決まる」ので、3 が出ていない 1・2 は「1（仮）」にした。この書き方で良いか'),
   ('W1','2003-10-01','2005-06-01','新しい例',Q0),
   ('D1','2007-05-15','2007-12-15','新しい例',Q0),('D1','2011-02-15','2011-08-15','新しい例',Q0),('D1','2021-05-01','2021-12-01','新しい例',Q0),('D1','2023-06-01','2023-12-31','新しい例',Q0),
   ('H4','2007-02-20','2007-03-25','新しい例',Q0),('H4','2012-04-20','2012-05-25','新しい例',Q0),('H4','2019-01-05','2019-02-10','新しい例',Q0),('H4','2024-02-01','2024-03-05','新しい例',Q0)]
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
    look.append({'id':f'EURUSD-DWV2-{tf}-{d(s)}','t':b,'s':1,'when':d(s),'kind':f'{TFJ[tf]}（{kind}）','q':q,'text':'買い目線・売り目線の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':m['vw']} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-s)//1440+6}})
    print(tf, d(s), d(b), len(ms), ' '.join(f"{d(m['t'])[2:]}{'買' if m['vw']>0 else '売'}{m['txt']}" for m in ms)[:230])
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(look))
