import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import rq, aq
kind, tag = sys.argv[1], sys.argv[2]
if kind == 'R':
    rq.V = {'base': rq.sl(), 'tp3': rq.sl(tp=3), 'tp3_tr1': rq.sl(tp=3, trail=1.0), 'tp3_tr15': rq.sl(tp=3, trail=1.5), 'tp3_tr3': rq.sl(tp=3, trail=3.0),
            'tp3_rs6': rq.sl(tp=3, rs=0.6), 'tp3_rs6_tr15': rq.sl(tp=3, rs=0.6, trail=1.5), 'tp25': rq.sl(tp=2.5)}
    rq.OUT = Path(__file__).parent / 'rq20'; rq.OUT.mkdir(exist_ok=True); rq.main('EURUSD', tag)
else:
    aq.OUT = Path(__file__).parent / 'rq20'; aq.OUT.mkdir(exist_ok=True)
    aq.main(sys.argv[3:], only=['base', 'act15', 'act2'], tag=tag)
