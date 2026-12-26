# 12/26 (user): show counts only from their start — each view's marks begin at its 起点 inside the item (no 7 / 13 out of nowhere).
# Items: what is still open from the comments, plus new examples.
import json, pandas as pd
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths
SP=paths.OUT
# the review page's data file: the current page copy (env REVIEW_DATA), else out/
RV=os.environ.get('REVIEW_DATA', os.path.join(paths.OUT, 'check_EURUSD.json'))
jm=lambda s: int((pd.Timestamp(s)-pd.Timestamp(0))//pd.Timedelta('1min'))+540
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
TFJ={'W1':'週足','D1':'日足','H4':'4時間足','H1':'1時間足'}
Q0='ダウの点で、買い目線（赤）と売り目線（青）を別々に数えた（どちらも起点から）。違う点は動かす・消す・足す。片方の目線だけで付けるならそれだけで良い。迷う所は「わからない」と書いてくれれば、そこは決まりに使わない'
C=[('H4','2011-03-25','2011-05-10','確認','【1 本の高値安値を外した後】4H と 1 時間足で「1 本の中で高値 → 安値（安値 → 高値）を付けた押しで、次の更新も小さい（0.8 ATR 未満）ものは波にしない」を入れた。さらに 4H は「深い押しなら、次の更新が小さくても数える」を 1・2 以外にも広げた（2005-02-23・02-28 のダブルトップの形が 5・7 になる）。4H で一番変わった所の一つ。違う点があれば直してください'),('H4','2006-07-25','2006-09-05','確認','【1 本の高値安値を外した後】4H と 1 時間足で「1 本の中で高値 → 安値（安値 → 高値）を付けた押しで、次の更新も小さい（0.8 ATR 未満）ものは波にしない」を入れた。さらに 4H は「深い押しなら、次の更新が小さくても数える」を 1・2 以外にも広げた（2005-02-23・02-28 のダブルトップの形が 5・7 になる）。4H で一番変わった所の一つ。違う点があれば直してください'),('H4','2018-08-25','2018-10-05','確認','【1 本の高値安値を外した後】4H と 1 時間足で「1 本の中で高値 → 安値（安値 → 高値）を付けた押しで、次の更新も小さい（0.8 ATR 未満）ものは波にしない」を入れた。さらに 4H は「深い押しなら、次の更新が小さくても数える」を 1・2 以外にも広げた（2005-02-23・02-28 のダブルトップの形が 5・7 になる）。4H で一番変わった所の一つ。違う点があれば直してください')]
if len(sys.argv)>1: C=[tuple(x) for x in json.load(open(sys.argv[1]))]
TAG=sys.argv[2] if len(sys.argv)>2 else 'DWV7'
MK={tf:json.load(open(f'{SP}/vwave_{tf}.json')) for tf in ('W1','D1','H4','H1')}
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
    look.append({'id':f'EURUSD-{TAG}-{tf}-{d(s)}','t':b,'s':1,'when':d(s),'kind':f'{TFJ[tf]}（{kind}）','q':q,'text':'買い目線・売り目線の数え','items':[],
      'marks':[{'t':m['t'],'p':m['p'],'txt':m['txt'],'vw':m['vw']} for m in ms],'lns':[],'pts':[{'k':'質問','c':[{'t':q,'s':'w'}]}],
      'ln':{'ta':b,'pa':0,'tb':b,'pb':0,'t0':b,'t1':b,'br':0,'pk':'-','tf':tf,'dow':True,'span':(b-s)//1440+6}})
    print(tf, d(s), d(b), len(ms), ' '.join(f"{d(m['t'])[2:]}{'買' if m['vw']>0 else '売'}{m['txt']}" for m in ms)[:230])
c=json.load(open(RV)) if os.path.exists(RV) else {}; c['look']=look; c['at']='2026-12-26'
json.dump(c,open(RV,'w'),ensure_ascii=False); print(len(look))
