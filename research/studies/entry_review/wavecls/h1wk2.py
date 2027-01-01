# 1/1 h1wk2（h1mb7 の数えで、ヒゲの決まりだけ WKV=2：ヒゲはその足の ATR で測り、ヒゲが押しの半分以上 → h1wk2.json。check は WKV なしで h1mb7 と同じか）。
# 1/1 h1mb7（NESTP=H1＋MB4=7・NBR=H1（週末を数えない）・KDN=H4,H1（深い押しは次の更新が小さくても波）・WK=2（ヒゲだけの押しは波にしない）→ h1mb7.json。check は MB4=6 だけで h1mb4 と同じか）。
# 1/1 h1mb4（NESTP=H1 に MB4=6：4 波以上の押しは H1 6 本以上 → h1mb4.json。check は MB4 なしで h1nestp と同じか）。
# 1/1 h1nestp（NESTP=H1：H4 の押しの先「n（なら）」でも H1 を数え直す → h1mb4.json。check は旗なしで今の数えと同じか）。元は 12/31 h1hold（MAHF=1 で案 1：H4 の押しの波では数え直す → h1hold2.json）: あなた「MA がクロスしている間は、その向きには数え直さない（逆のクロスで切り替え、その時は今までと同じような数えに）。確定じゃないけど、
#  一回数え直してデータがどう変わるか、チャートも見たい。1 時間足だけで」→ vcore の MAH=H1 で、入りの時点の H1 の数え（vnow.snapshot、その時に分かっていた点だけ）を付け直す。
#  対象：dup==1・H4 自分の向き 4・6 波・H1 MA クロス済み。出力 results/<dir>/h1hold.json {"te,v": {own, opp}}。使い方：python3 h1hold.py AUDJPY [check]
import os, sys, json, time
SYM = sys.argv[1]; CHECK = len(sys.argv) > 2
os.environ['SYM'] = SYM
os.environ['NESTP'] = 'H1'
os.environ['MB4'] = '6'
os.environ.update(MB4='7', NBR='H1', KDN='H4,H1', WK='2')
if not CHECK: os.environ['WKV'] = '2'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
exec(open(os.path.join(HERE, 'label.py')).read().split('out = []')[0].split("E = json.load")[0])
num = __import__('re')
exec('def state' + open(os.path.join(HERE, 'label.py')).read().split('def state')[1].split('out = []')[0])
import re, unicodedata
num = lambda s: int(re.match(r'\d+', unicodedata.normalize('NFKC', s)).group()) if re.match(r'\d+', unicodedata.normalize('NFKC', s)) else None
D = {'EURUSD': 'eu21c', 'AUDUSD': 'au21c', 'EURJPY': 'ej21', 'USDJPY': 'uj21', 'CADJPY': 'cj21', 'USDCAD': 'uc21', 'AUDJPY': 'aj21', 'GBPUSD': 'gu21', 'GBPJPY': 'gj21', 'USDCHF': 'uf21', 'CHFJPY': 'cf21'}[SYM]
R = os.path.join(HERE, '..', 'results', D); A = json.load(open(f'{R}/all.json'))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
E = [e for e in A if e['dup'] == 1 and own(e, 'H4') in (4, 6) and e['ma'].get('x')]
if CHECK: E = E[::max(1, len(E) // 25)]
NP = json.load(open(f'{R}/h1mb7.json'))
out = {}; t0 = time.time(); bad = 0
for k, e in enumerate(E):
    te = e['te']; now = te if pagetime.usdst(te) else te - 60
    M = vnow.snapshot(now)['H1']
    x = dict(own=state(M, e['v'], te), opp=state(M, -e['v'], te)); out[f"{te},{e['v']}"] = x
    if CHECK and x['own'] != NP.get(f"{te},{e['v']}", {}).get('own'): bad += 1; print('違う', te, e['v'], (x['own'] or {}).get('n'), own(e, 'H1'))
if CHECK: print(SYM, '確かめ', len(E), '件、違う', bad, f'{time.time() - t0:.0f}s')
else: json.dump(out, open(f'{R}/h1wk2.json', 'w')); print(SYM, len(out), f'{time.time() - t0:.0f}s')
