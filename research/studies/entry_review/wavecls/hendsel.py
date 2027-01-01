# 1/1 A5 hendsel: あなた「上の時間足を抜けたら下の数えが終わる。意図通りになっているか、上を越えてから数え直せているかをチェックしたい」。
#  決めた数え（D1・H4・H1 に新しい決まり＋PEND）と、それに HEND（A5）を足した数えを、入りの時点で比べる。入りは変わらない。
#  出力 results/sel_hend_<SYM>_20270101.json {"te,v": {"old": {D1,H4,H1}, "new": {...}, "ends": [A5 で終わった所]}}。使い方：SYM=EURUSD python3 wavecls/hendsel.py [件数]
import os, sys, json, time
SYM = os.environ.get('SYM', 'EURUSD')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, vcore, pagetime
import re, unicodedata
num = lambda s: int(re.match(r'\d+', unicodedata.normalize('NFKC', s)).group()) if re.match(r'\d+', unicodedata.normalize('NFKC', s)) else None
exec('def state' + open(os.path.join(HERE, 'label.py')).read().split('def state')[1].split('out = []')[0])
T3 = 'D1,H4,H1'
DEC = dict(NESTP=T3, MBTF=T3, MB4='7', MB4TF=T3, NBR=T3, KDN=T3, KDTF='W1,D1,H4,H1', WK='2', WKTF=T3, WKV='2', PEND=T3)   # 決めた数え（htfall の BASETF=D1,H4 ＋ PEND）
NEW = dict(DEC, HEND=T3)
def env(d):
    for k in set(NEW): os.environ.pop(k, None)
    os.environ.update(d)
HOLD = {'EURUSD': (2008, 2015, 2020), 'AUDJPY': (2004, 2009, 2024)}[SYM]
D = {'EURUSD': 'eu21c', 'AUDJPY': 'aj21'}[SYM]
R = os.path.join(HERE, '..', 'results', D); A = [e for e in json.load(open(f'{R}/all.json')) if e['dup'] == 1 and e['yr'] not in HOLD]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 160
A.sort(key=lambda e: e['te']); E = [A[round(i * (len(A) - 1) / (N - 1))] for i in range(N)]
out = {}; t0 = time.time()
for e in E:
    te = e['te']; now = te if pagetime.usdst(te) else te - 60; x = {}
    for nm, d in (('old', DEC), ('new', NEW)):
        env(d); vcore.HENDLOG.clear(); M = vnow.snapshot(now); x[nm] = {tf: dict(own=state(M[tf], e['v'], te), opp=state(M[tf], -e['v'], te)) for tf in ('D1', 'H4', 'H1')}
    x['ends'] = list(vcore.HENDLOG); out[f"{te},{e['v']}"] = x
env({})
json.dump(out, open(os.path.join(HERE, '..', 'results', f'sel_hend_{SYM}_20270101.json'), 'w'), ensure_ascii=False)
ch = {tf: sum(1 for x in out.values() if x['old'][tf] != x['new'][tf]) for tf in ('D1', 'H4', 'H1')}
print(SYM, len(out), '変わった', ch, f'{time.time() - t0:.0f}s')
