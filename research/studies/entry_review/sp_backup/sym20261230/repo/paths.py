# Where the wave-count scripts read and write (12/26: everything inside the repo, so a new session can rebuild it).
# DOW: the Dow pivots (repo). OUT: rebuilt outputs (not committed). PKL: the M5 bars in server time, rebuilt from the repo's
# EURUSD_m1_M5.csv.gz by mk_long_server.py when missing (70 MB, not committed). RES: frozen results (v2) and the check items.
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ER = os.path.dirname(HERE)
DOW = os.environ.get('WAVE_DOW', os.path.join(ER, 'trendline_data', 'dow')); RES = os.path.join(ER, 'results'); DB = os.path.join(ER, 'db')
OUT = os.environ.get('WAVE_OUT', os.path.join(HERE, 'out')); os.makedirs(OUT, exist_ok=True)
PKL = os.environ.get('WAVE_PKL', os.path.join(HERE, 'cache', 'EURUSD_long_server.pkl'))
def pkl():
    if not os.path.exists(PKL):
        os.makedirs(os.path.dirname(PKL), exist_ok=True)
        subprocess.run([sys.executable, os.path.join(ER, 'mk_long_server.py'), PKL], check=True)
    return PKL
