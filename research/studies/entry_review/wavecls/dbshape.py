# 12/27 (user: 「高値の位置関係より、ネックの山が 2 つの谷の真ん中ぐらいにあること、めちゃくちゃ長いヒゲがないこと、横幅が U の形になっているか。
#  ストーンとなっていたらきつい。キュッとなっていたり」): shape numbers of the double bottoms the user judged (DB 17 + DB2 50), H4, buy terms.
#  Run inside cand_v7's set-up. Out: results/db_shape.json
import os, json, re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
import numpy as np
N={}
for l in open('db/whynot_20261227o.jsonl'):
    try: y=json.loads(l[l.index('{'):]); N[y['id']]=y['data']
    except: pass
P=json.load(open('results/db_pick.json'))+json.load(open('results/db_pick50.json'))
I=json.load(open('results/chk_db_20261227.json'))+json.load(open('results/chk_db50_20261227.json'))
BAD_TXT=('ダメ','おかしい','綺麗じゃない','入れない','ではない')
out=[]
for pk,it in zip(P,I):
    note=(N.get(it['id']) or {}).get('note') or ''
    if not note: continue
    good = note.startswith('きれいなダブルボトム') or note.startswith('【きれいなダブルボトム')
    v=pk['v']; hh,ll,cc=(Hh,Hl,Hc) if v>0 else (-Hl,-Hh,-Hc)
    ka,kb=HJ.searchsorted(pk['ta']),HJ.searchsorted(pk['tb']); A=A4[kb]
    seg=hh[ka:kb+1]; jn=int(np.argmax(seg)); kn=ka+jn; neck=seg[jn]; p1,p2=ll[ka],ll[kb]; lo=min(p1,p2); dep=(neck-max(p1,p2))/A
    pc=np.r_[cc[kn-1:kn]]
    wick_n=(neck-max(cc[kn],cc[kn-1]))/A                     # neck bar's upper wick (open ~ previous close)
    wick_1=(min(cc[ka],cc[ka-1])-p1)/A; wick_2=(min(cc[kb],cc[kb-1])-p2)/A   # lower wicks of the two lows
    pos=(kn-ka)/max(1,kb-ka)
    rng=(hh[ka:kb+1]-ll[ka:kb+1]); big=rng.max()/(neck-lo)  # 縦の 1 本: the biggest bar's range / the whole height
    # U or V: bars from each low that stay in the bottom third of the height (lows within (neck-lo)/3 of the low)
    th=lo+(neck-lo)/3; u1=int((ll[ka:kn+1]<=th).sum()); u2=int((ll[kn:kb+1]<=th).sum())
    # ストーン: the drop into the 1st low: ATR per bar over the last 6 bars before it
    drop=(hh[max(0,ka-6):ka+1].max()-p1)/A
    # うだうだ: bars from the 2nd low to the neck break (first close above the neck)
    k=kb+1
    while k<len(cc) and cc[k]<=neck and k<kb+40: k+=1
    out.append(dict(id=it['id'],good=good,note=note[:80],r=pk['r'],d=pk['d'],w=int(kb-ka),pos=round(pos,2),dep=round(dep,2),wn=round(wick_n,2),w1=round(wick_1,2),w2=round(wick_2,2),
                    big=round(float(big),2),u1=u1,u2=u2,drop6=round(float(drop),2),brk=int(k-kb),mfe=round(pk['mfe'],2)))
json.dump(out,open('results/db_shape.json','w'),ensure_ascii=False,default=float); print(len(out), sum(x['good'] for x in out))
