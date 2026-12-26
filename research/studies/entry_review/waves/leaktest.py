# 12/26: look-ahead test for the as-of-time count. For each time t: cut the M5 bars and the Dow pivots at t, rebuild everything from
# that cut data alone, and compare with the full-data count viewed at t. They must be the same (a difference = the count used the future).
import os, sys, json, subprocess, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import paths
TMP = sys.argv[1]; TS = sys.argv[2:]
BL = {'D1': 1440, 'H4': 240, 'H1': 60}
m = pd.read_pickle(paths.pkl()); jst = ((m.index - pd.Timestamp(0)) // pd.Timedelta('1min')) + 360
full = os.path.join(TMP, 'full.json')
subprocess.run([sys.executable, os.path.join(HERE, 'vnow.py'), '--json', full] + TS, check=True)
F = json.load(open(full)); bad = 0
for a in TS:
    now = int((pd.Timestamp(a) - pd.Timestamp(0)) // pd.Timedelta('1min')); d = os.path.join(TMP, a.replace(' ', '_').replace(':', ''))
    os.makedirs(d + '/dow', exist_ok=True); os.makedirs(d + '/out', exist_ok=True)
    m[(jst + 5 <= now)].to_pickle(d + '/m.pkl')                      # M5 bars closed by t
    for tf in BL:
        D = json.load(open(f'{paths.DOW}/dow_EURUSD_{tf}.json')); D['piv'] = [r for r in D['piv'] if r[4] + BL[tf] <= now]
        json.dump(D, open(f'{d}/dow/dow_EURUSD_{tf}.json', 'w'))
    env = dict(os.environ, WAVE_PKL=d + '/m.pkl', WAVE_DOW=d + '/dow', WAVE_OUT=d + '/out')
    subprocess.run([sys.executable, os.path.join(HERE, 'vnow.py'), '--json', d + '/cut.json', a], check=True, env=env)
    C = json.load(open(d + '/cut.json'))[a]
    for tf in ('W1', 'D1', 'H4', 'H1'):
        x = {(q['t'], q['vw'], q['txt']) for q in F[a][tf]}; y = {(q['t'], q['vw'], q['txt']) for q in C[tf]}
        if x != y: bad += 1; print(a, tf, '全データだけ', sorted(x - y)[-4:], '切ったデータだけ', sorted(y - x)[-4:])
    print(a, 'ok' if not bad else '')
print('先読みなし' if not bad else f'★ 先読みあり {bad}')
