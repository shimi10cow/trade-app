# 1/1 htfall（NEWTF で新しい決まりを入れる時間足を選ぶ。既定は W1,D1,H4 → htfall.json、他は htf_<tfs>.json）: あなた「週足・日足・4 時間も同時に振り直して確認する。H1 と同じ考え方で。差分があったら入力する。ビフォーアフターが見られる所で」
#  案 1＝今（H1 だけ新しい数え）、案 2＝週足・日足・H4 にも同じ決まり（NESTP・MB 2 本・NBR・MB4 7 本・KDN・WK 2／WKV 2）。入りの時点の数え（vnow.snapshot）。
#  出力 results/<dir>/htfall.json {"te,v": {"old": {W1, D1, H4, H1}, "new": {...}}}（各 own の状態）。入りは変わらない。
import os, sys, json, time
SYM = sys.argv[1]; os.environ['SYM'] = SYM
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
import re, unicodedata
exec(open(os.path.join(HERE, 'label.py')).read().split('out = []')[0].split("E = json.load")[0])
exec('def state' + open(os.path.join(HERE, 'label.py')).read().split('def state')[1].split('out = []')[0])
num = lambda s: int(re.match(r'\d+', unicodedata.normalize('NFKC', s)).group()) if re.match(r'\d+', unicodedata.normalize('NFKC', s)) else None
OLD = dict(NESTP='H1', MB4='7', NBR='H1', KDN='H4,H1', WK='2', WKV='2')
ALL = 'W1,D1,H4,H1'
NT = os.environ.get('NEWTF', 'W1,D1,H4').split(',')
J = lambda *x: ','.join(t for t in ('W1', 'D1', 'H4', 'H1') if t in set(x))
NEW = dict(NESTP=J('H1', *[t for t in NT if t != 'W1']), MBTF=J('H4', 'H1', *NT), MB4='7', MB4TF=J('H1', *NT), NBR=J('H1', *NT), KDN=J('H4', 'H1', *NT), KDTF=ALL, WK='2', WKTF=J('H1', *NT), WKV='2')
BT = [t for t in os.environ.get('BASETF', '').split(',') if t]   # 1/1: TFs already decided (new rules in both 案 1 and 案 2)
if BT: OLD = dict(OLD, NESTP=J('H1', *BT), MBTF=J('H4', 'H1', *BT), MB4TF=J('H1', *BT), NBR=J('H1', *BT), KDN=J('H4', 'H1', *BT), KDTF=ALL, WKTF=J('H1', *BT))
NX = dict(kv.split('=', 1) for kv in os.environ.get('NEWX', '').split(';') if kv)   # 1/1: extra flags for 案 2 only, e.g. NEWX='PEND=D1,H4,H1'
NEW = dict(NEW, **NX)
OUTF = 'htfall.json' if NT == ['W1', 'D1', 'H4'] else 'htf_' + '_'.join(NT) + '.json'
print(NEW)
def env(d):
    for k in set(OLD) | set(NEW) | {'PEND'}: os.environ.pop(k, None)
    os.environ.update(d)
D = {'EURUSD': 'eu21c', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'CADJPY': 'cj21', 'EURJPY': 'ej21', 'USDCHF': 'uf21', 'AUDUSD': 'au21c', 'USDJPY': 'uj21', 'USDCAD': 'uc21', 'GBPUSD': 'gu21', 'CHFJPY': 'cf21'}[SYM]
R = os.path.join(HERE, '..', 'results', D); A = json.load(open(f'{R}/all.json'))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
E = [e for e in A if e['dup'] == 1 and own(e, 'H4') in (4, 6) and e['ma'].get('x')]
ALLE = os.environ.get('ALLE') == '1'   # 1/1: every entry (dup 1), not only the old base
if ALLE: E = [e for e in A if e['dup'] == 1]; OUTF = OUTF.replace('.json', '_all.json')
if NX: OUTF = OUTF.replace('.json', '_' + os.environ.get('NEWXN', 'x') + '.json')
if len(sys.argv) > 2: E = E[:int(sys.argv[2])]
out = {}; t0 = time.time()
for e in E:
    te = e['te']; now = te if pagetime.usdst(te) else te - 60; x = {}
    for nm, d in (('old', OLD), ('new', NEW)):
        env(d); M = vnow.snapshot(now); x[nm] = {tf: state(M[tf], e['v'], te) for tf in ('W1', 'D1', 'H4', 'H1')}
    out[f"{te},{e['v']}"] = x
env({})
json.dump(out, open(f'{R}/' + OUTF, 'w')); print(SYM, len(out), f'{time.time() - t0:.0f}s')
