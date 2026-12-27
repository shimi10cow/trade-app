# 12/27 (user comment on EURUSD-PH-2006-03-15 / 2011-05-27: 「なんでダブルボトムで拾えないか調べる」): for an entry, every pair of consecutive
#  H4 lows in the 120 days before it and the first dbneck() condition each pair fails. Run inside cand_v7's set-up; TE, V, PX env.
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
import pandas as pd
ts=lambda t: pd.Timestamp(int(t)*60,unit='s').strftime('%m-%d %H:%M')
te=int(os.environ['TE']); v=int(os.environ['V']); px=float(os.environ['PX'])
E=[e for e in json.load(open('results/wide_tlc/wide.json')) if e['te']==te and e['v']==v][0]; t=E['t0']
j=HJ.searchsorted(t,'right')-1
P=P4[:PK['H4'].searchsorted(t,'right')]
Lo=[r for r in P if r[1]==-v and r[2]>=t-120*1440]
hh=Hh if v>0 else -Hl
print('入り',ts(te),'触れた所',px,'ATR4',round(A4[j],5), '根拠', E['line'])
for y in range(len(Lo)-1,max(0,len(Lo)-12),-1):
    a_,b=Lo[y-1],Lo[y]; ka,kb=HJ.searchsorted(a_[2]),HJ.searchsorted(b[2]); A=A4[min(kb,len(A4)-1)]; p1,p2=v*a_[3],v*b[3]
    why=[]
    if not 6<=kb-ka<=60: why.append(f'離れ {kb-ka} 本（6〜60）')
    d=(p2-p1)/A
    if not 0<=d<=0.5: why.append(f'2つ目−1つ目 {d:.2f} ATR（0〜0.5）')
    neck=hh[ka:kb+1].max(); ext=min(p1,p2)
    if neck-max(p1,p2)<A: why.append(f'ネックまで {(neck-max(p1,p2))/A:.2f} ATR（1 以上）')
    if neck-ext>=6*A: why.append(f'谷 {(neck-ext)/A:.1f} ATR（6 未満）')
    k0=max(0,ka-60); rise=(hh[k0:ka+1].max()-ext)/A
    if not 4<=rise<8: why.append(f'前の動き {rise:.1f} ATR（4〜8）')
    st=S4[T4.searchsorted(a_[2],'right')-1][1]
    if st!=-v: why.append('1つ目の時 4H が逆向きでない')
    born=None
    for k in range(kb+1,min(kb+31,j+1)):
        if v*Hc[k]<ext: break
        if v*Hc[k]>neck: born=k; break
    if born is None: why.append('30 本以内にネック抜けなし')
    elif t-HJ[born]>30*1440: why.append('抜けから 30 日超')
    print(f"安値 {ts(a_[2])} {a_[3]:.5f} → {ts(b[2])} {b[3]:.5f} ネック {v*neck:.5f}：", '・'.join(why) or '合格')
