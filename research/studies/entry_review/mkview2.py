# 12/26 (user): show counts only from their start — each view's marks begin at its 起点 inside the item (no 7 / 13 out of nowhere).
# Items: what is still open from the comments, plus new examples.
import json, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'
jm=lambda s: int((pd.Timestamp(s)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
TFJ={'W1':'週足','D1':'日足','H4':'4時間足'}
Q0='ダウの点で、買い目線（赤）と売り目線（青）を別々に数えた（どちらも起点から）。違う点は動かす・消す・足す。片方の目線だけで付けるならそれだけで良い。迷う所は「わからない」と書いてくれれば、そこは決まりに使わない'
C=[('D1','2006-10-01','2007-07-31','確認','日足 2006〜07：「1 波が大きすぎる（日足の ATR の 8 倍以上＝週足の波）時は、その押しの中でダウが上に切り替わった所（安値の後に、前の戻り高値を超えた所）から、日足を数え直す」にした。1/26 起点・2/2 が 1 になる。合っているか'),
   ('D1','2018-02-01','2018-08-15','確認','日足 2018：あなたの 5（5/29）・6（6/14）は、6/21 の安値がほぼ同じ所（5/29 とほぼ同値）なのでまとめたと読んだ。でも「深い押しなら、次の更新が小さくても数える」を日足に入れると他で点が増えすぎた。この 6 を取る理由は「深い押し」以外に何か'),
   ('H4','2017-06-15','2017-08-05','確認','4H 2017-07：「トレンド継続中、7/26 は起点ではない」。7/26 の安値は押し安値（7/24）を少し（0.5 ATR）割っただけ。でも「少し割っただけなら続ける」を入れると 4H の他の所が崩れる。何を見て「まだ続いている」と判断したか'),
   ('W1','2006-01-01','2007-12-31','新しい例',Q0),
   ('D1','2016-01-01','2016-12-31','新しい例',Q0),('D1','2022-02-15','2022-12-31','新しい例',Q0),
   ('H4','2010-04-01','2010-05-05','新しい例',Q0),('H4','2018-10-01','2018-11-05','新しい例',Q0),('H4','2025-05-01','2025-06-05','新しい例',Q0)]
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
    look.append({'id':f'EURUSD-DWV4-{tf}-{d(s)}','t':b,'s':1,'when':d(s),'kind':f'{TFJ[tf]}（{kind}）','q':q,'text':'買い目線・売り目線の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':m['vw']} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-s)//1440+6}})
    print(tf, d(s), d(b), len(ms), ' '.join(f"{d(m['t'])[2:]}{'買' if m['vw']>0 else '売'}{m['txt']}" for m in ms)[:230])
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(look))
