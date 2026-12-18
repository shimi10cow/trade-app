"""Run a pfx study on broker-time data: python runbrk.py <module> <outdir> <HS or -> <tag,tag> <key> [key...]"""
import sys, importlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import brk; brk.install()
mod = importlib.import_module(sys.argv[1]); out = Path(__file__).parent / sys.argv[2]; out.mkdir(exist_ok=True); mod.OUT = out
if sys.argv[3] != '-': mod.HS = [None if x == 'None' else (float(x) if '.' in x else int(x)) for x in sys.argv[3].split(',')]
for tag in sys.argv[4].split(','):
    for k in sys.argv[5:]: mod.main(k, tag)
