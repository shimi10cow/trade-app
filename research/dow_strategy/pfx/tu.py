import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import tq, pandas as pd
from mt5_ea.live.eas.h4gate import gate
from mt5_ea.live.eas.pgate import gate as pgate
tq.V = {'T': tq.V['T'], 'Topen': tq.V['Topen'], 'Tband': tq.V['Tband'],
        'T@US30式': lambda F, e: pgate(gate(lambda F, env: tq.eng(F, env, kind='T'), 'open'), 'band')(F, e)}
tq.OUT = Path(__file__).parent / 'tu'; tq.OUT.mkdir(exist_ok=True)
for tag in sys.argv[2:]: tq.main(sys.argv[1], tag)
