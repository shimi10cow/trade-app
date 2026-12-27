import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('jk2.py').read())
mm={}; [mm.setdefault((d.year,d.month),[]).append(d) for d in C2]; T1={v[-1] for k,v in mm.items() if k!=(2026,12)}; nx=dict(zip(C2,C2[1:]))
print('月末最終営業日のポンドの強さとJ:',[(str(d)[2:],round(float(vJ[d]),2),'当日' if d in aJ else '-','翌日' if nx[d] in aJ else '-',round(float(vJ[nx[d]]),2)) for d in sorted(T1)])
gF=set(A[(A.strategy=='F')&(A.pair=='GBP/USD')].date); print('Jの条件を満たした日 × Fのポンド売りの有無',{k:(sum((d in aJ) for d in q),len(q)) for k,q in {'F有':[d for d in C2 if vJ[d]<=-.9 and d in gF],'F無':[d for d in C2 if vJ[d]<=-.9 and d not in gF]}.items()})
F={d for d in C2 if vJ[d]<=-.9}; G2={nx[d] if d in T1 else d for d in F}; print('翌日回し版 的中',len(G2&aJ),'発火',len(G2),'実際',len(lim(aJ)),'余分',sorted(map(str,G2-aJ)),'漏れ',sorted(map(str,lim(aJ)-G2)))
