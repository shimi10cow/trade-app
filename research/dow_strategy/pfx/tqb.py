import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import brk; brk.install()
import tq; tq.OUT = Path(__file__).parent / 'b_tq'; tq.OUT.mkdir(exist_ok=True)
tag = sys.argv[1]
for s in sys.argv[2:]: tq.main(s, tag)
