import os,sys,json
src=open('cand_v7.py').read(); cut=src.index('for name,a,b in WIN: E_+=episodes'); exec(src[:cut])
CASES=json.loads(os.environ['CASES']); D=json.load(open(os.environ['DIAG']))['log']
def why(v,t0,lv,a4):
    i0,i1=MJ.searchsorted(t0,'left' if TRIGSAME else 'right'),MJ.searchsorted(t0+TOUCHH*60,'right'); a=max(0,MJ.searchsorted(t0-24*60))
    mg=float(os.environ.get('TMG','0'))*a4; X=(Ml if v>0 else Mh); at=lambda x: -1.0*a4<=v*(x-lv)<=TOUCHTOL*a4; R={}
    for i in range(i0,i1):
        if v*(X[i]-lv)<-1.0*a4: return f'失敗 at {ts(MJ[i])}'
        P=(zigzag_m(a,i) if ZZM else zigzag(a,i,ZZ*a4)); seg=X[a:i]; li=a+int(seg.argmin() if v>0 else seg.argmax()); lo=float(X[li])
        H=[p for p in P if p[0]==v and p[1]<li]
        if not at(lo): r=f'dow: 一番の安値 {ts(MJ[li])} が線から {v*(lo-lv)/a4:+.2f} ATR4（-1〜{TOUCHTOL} の外）'
        elif not H: r=f'dow: 一番の安値 {ts(MJ[li])} の前に確定した高値なし'
        else:
            L=H[-1][2]
            if v*(L-lo)<PROM*a4: r=f'dow: 出入口 {ts(MJ[H[-1][1]])} が安値から {v*(L-lo)/a4:.2f} ATR4（PROM {PROM} 未満）'
            elif (v*(Mc[li+1:i]-L)>mg).any(): r=f'dow: 出入口 {ts(MJ[H[-1][1]])} はもう終値で抜けていた'
            elif not v*(Mc[i]-L)>mg: r=f'dow: 出入口 {ts(MJ[H[-1][1]])} まだ抜けていない（あと {v*(L-Mc[i])/a4:.2f} ATR4）'
            else: r='dow OK'
        Q=[p for p in P if p[0]==v]
        if not Q: d='db: 高値なし'
        else:
            m,L=Q[-1][1],Q[-1][2]; bot=X[m+1:i]
            if not len(bot): d='db: 最後の高値の後の足なし'
            else:
                bi=m+1+int(bot.argmin() if v>0 else bot.argmax()); b=float(X[bi]); pl=[p for p in P if p[0]==-v and p[1]<m]
                d='db: 前の安値なし' if not pl else f'db: 底 {ts(MJ[bi])} {v*(b-lv)/a4:+.2f}・1 つ目 {ts(MJ[pl[-1][1]])} {v*(pl[-1][2]-lv)/a4:+.2f}・差 {abs(pl[-1][2]-b)/a4:.2f}・ネック {ts(MJ[m])} 上 {v*(L-b)/a4:.2f}'
        R.setdefault((r,d),[]).append(ts(MJ[i]))
    return '\n'.join(f'   {v_[0][-5:]}〜{v_[-1][-5:]}（{len(v_)} 本） {k[0]} ｜ {k[1]}' for k,v_ in R.items())
import pandas as pd
ts=lambda t: pd.Timestamp(int(t-15)*60_000_000_000).strftime('%m-%d %H:%M')
for s,v in CASES:
    t=int(pd.Timestamp(s).value//60_000_000_000)+15; e=min([e for e in D if e['v']==v],key=lambda e:abs(e['t0']-t))
    print(f'\n## {s} {"買" if v>0 else "売"} {e["line"]} 触れた {ts(e["t0"])} lv {e["lv"]:.5f} ATR4 {e["a4"]:.5f} ZZM {ZZM}'); print(why(v,e['t0'],e['lv'],e['a4']),flush=True)
