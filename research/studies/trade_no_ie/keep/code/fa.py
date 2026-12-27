import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('sim.py').read().split("old={k:len")[0])
a=set(A[(A.strategy=='F')&(A.pair=='AUD/USD')&(A.date<=L1)].date); f={d for d in Cs if lo[d]==True}; print('豪ドル 20日安値だけ(他の除外なし)',len(a&f),len(f),len(a),'余分',sorted(map(str,f-a)),'漏れ',sorted(map(str,a-f)))
