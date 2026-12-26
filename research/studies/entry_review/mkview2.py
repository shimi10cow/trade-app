# 12/26 (user): show counts only from their start — each view's marks begin at its 起点 inside the item (no 7 / 13 out of nowhere).
# Items: what is still open from the comments, plus new examples.
import json, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'
jm=lambda s: int((pd.Timestamp(s)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
TFJ={'W1':'週足','D1':'日足','H4':'4時間足'}
Q0='ダウの点で、買い目線（赤）と売り目線（青）を別々に数えた（どちらも起点から）。違う点は動かす・消す・足す。片方の目線だけで付けるならそれだけで良い。迷う所は「わからない」と書いてくれれば、そこは決まりに使わない'
C=[('D1','2006-10-01','2007-08-31','確認','【新しい数え方】上位足の波ごとに、下位足を 1 から数え直すようにした：日足は週足の偶数の波（押し）が終わる所で、4H は日足の偶数の波が終わる所で、起点から数え直す。日足 2006：6/13（週足 8 の押しの終わり）が起点、7/24 が 1。ただ 1 月は週足 6 の押しの終わり（1/12）で数え直すので、前の答えの 1/26 起点が 1/12 になった。どちらが良いか'),
   ('H4','2017-06-15','2017-08-05','確認','【新しい数え方】4H 2017：7/5（日足 6 の押しの終わり＝日足の次の波の始まり）から 4H を数え直した。7/7 が 1、その後 2・3…。合っているか'),
   ('D1','2011-04-20','2011-10-15','確認','【新しい数え方で変わった所】日足 2011：前は「全部合ってる」だった。週足の押しの終わり（8/29 ごろ）で日足を数え直したので、9/12 が 3 → 1 になった。これで良いか'),
   ('H4','2021-03-01','2021-04-10','確認','【新しい数え方で変わった所】4H 2021-03：前は「全部合ってる」だった。日足の押しの終わり（3/12・3/18）で 4H を数え直したので、売りの 4・5 が起点・1・2… になった。これで良いか（上位足の押しの中でも数え直すか、上位足の押し目・戻りの終わりだけで良いか）')]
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
    look.append({'id':f'EURUSD-DWV5-{tf}-{d(s)}','t':b,'s':1,'when':d(s),'kind':f'{TFJ[tf]}（{kind}）','q':q,'text':'買い目線・売り目線の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':m['vw']} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-s)//1440+6}})
    print(tf, d(s), d(b), len(ms), ' '.join(f"{d(m['t'])[2:]}{'買' if m['vw']>0 else '売'}{m['txt']}" for m in ms)[:230])
c=json.load(open(f'{SP}/review/data/check_EURUSD.json')); c['look']=look; c['at']='2026-12-26'
json.dump(c,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(look))
