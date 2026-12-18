import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import brk; brk.install()
import rq, aq
kind, tag = sys.argv[1], sys.argv[2]
OUT = Path(__file__).parent / 'b_rq'; OUT.mkdir(exist_ok=True)
if kind == 'R':
    rq.V = {'base': rq.sl(), 'tp3': rq.sl(tp=3), 'tp3_tr1': rq.sl(tp=3, trail=1.0), 'tp3_tr15': rq.sl(tp=3, trail=1.5), 'tp25': rq.sl(tp=2.5),
            'tp25_tr15': rq.sl(tp=2.5, trail=1.5), 'tp2_tr1': rq.sl(tp=2, trail=1.0), 'tp3half': rq.sl(tp=3, half=True), 'tp3_rs6': rq.sl(tp=3, rs=0.6)}
    rq.OUT = OUT; rq.main('EURUSD', tag)
else:
    aq.OUT = OUT; aq.main(sys.argv[3:], only=['base', 'act15', 'act2'], tag=tag)
