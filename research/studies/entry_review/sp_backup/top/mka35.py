# 1/1 mkctn: あなた「今回の引き方で変わった所（こういう調整 TL を引くようになる）だけ何個か出して」。選び results/sel_ctnew_20270101.json（wavecls/ctnew.py）。線は「今の線・新しい線・同じ線」。
# (from mkct) 1/1 mkct: あなた「調整 TL が引けたものと引けなかったものを H1・H4・日足それぞれ出して。エントリー前の調整 TL と転換確認の調整 TL。40〜50 件」。選び results/sel_ctnew_20270101.json（wavecls/ctsel.py）。
#  見せる時間足は組の時間足。見つけた線を描く（引けていない組は線なし）。ボタンは線が合っているか（-CT-）。入りは変わらない。
# (from mkhw) 1/1 mkw1（FTF で時間足を選ぶ）: あなた「1 チャートにつき 1 つの時間足。上から、週足から」「切り替えで波の変わった所以外は全部同じに」。案 1＝今の数え、案 2＝FTF の波の点だけ新しい決まり（他の時間足の点と、押し・クロス・入るなどの印は案 1 と同じ）。
# 1/1 mkhtf: あなた「週足・日足・4 時間も同時に振り直して確認する。H1 と同じ考え方で、ビフォーアフターが見られる所で」。案 1＝今（H1 だけ新しい数え）、案 2＝週足・日足・H4 にも同じ決まり。選び results/sel_htf_20270101.json（wavecls/htfall.py）。
# 1/1 mkwk2: あなた「その直しで出す」（ヒゲの決まり：その足の ATR・ヒゲが押しの半分以上）。案 1＝前の直し後（WK=2）、案 2＝ヒゲの決まりだけ直したもの（WKV=2）。選び results/sel_htf_20270101.json。
# 1/1 mkmb7: あなた「1 番（週末）は絶対修正、2 番（7 本）はやってみる、3 番はやらない、4 番（長い押しの抜け）は調べて、5 番（ヒゲだけの押し）は避けたい」。
#  案 1＝6 本の条件（NESTP=H1・MB4=6）、案 2＝直し後（MB4=7・NBR=H1・KDN=H4,H1・WK=2）。選び results/sel_htf_20270101.json（wavecls/h1mb7.py）。入りは変わらない。
# 1/1 mkmb4: あなた「6 本以上で出す」。案 1＝新しい数え（NESTP=H1）、案 2＝それに 4 波以上の押しは H1 6 本以上（MB4=6）。選び results/sel_htf_20270101.json（wavecls/h1mb4.py）。入りは変わらない。
# (from mknestp)
import os, json, re, sys
FTF = os.environ.get('FTF', 'W1'); FTN = {'W1': '週足', 'D1': '日足', 'H4': 'H4', 'H1': 'H1'}[FTF]
_NT = os.environ.get('NEWTF', FTF).split(','); _J = lambda *x: ','.join(t for t in ('W1', 'D1', 'H4', 'H1') if t in set(x))   # 1/1: which TFs get the new rules (the TFs above FTF keep theirs unless listed)
NEWENV = dict(NESTP=_J('H1', *[t for t in _NT if t != 'W1']), MBTF=_J('H4', 'H1', *_NT), MB4TF=_J('H1', *_NT), NBR=_J('H1', *_NT), KDN=_J('H4', 'H1', *_NT), KDTF='W1,D1,H4,H1', WKTF=_J('H1', *_NT))
_BT = [t for t in os.environ.get('BASETF', '').split(',') if t]   # 1/1: TFs already decided (new rules in both 案 1 and 案 2)
BASEENV = dict(NESTP=_J('H1', *_BT), MBTF=_J('H4', 'H1', *_BT), MB4TF=_J('H1', *_BT), NBR=_J('H1', *_BT), KDN=_J('H4', 'H1', *_BT), KDTF='W1,D1,H4,H1', WKTF=_J('H1', *_BT)) if _BT else {}
SAMETF = [t for t in os.environ.get('SAMETF', '').split(',') if t]   # 1/1: TFs drawn from the new count in both 案 1 and 案 2 (H1 check: H4 is decided)
GRP0 = tuple(g.replace('週足', FTN) for g in ('F1 週足の番号が減った', 'F2 週足の番号が増えた', 'F3 今は数えなし → 新しく数えた', 'F4 番号は同じで起点が変わった'))
SYM_ = sys.argv[1]
import json as _j
# 1/1 mknestp v2: あなた「どこを見てほしいか分からないので、切り替えボタンで両方見られるように。その時点の見方で（振り直しはいいが、トレードに影響しないように）」。
#  案 1＝今の数え（印）、案 2＝新しい数え（ghost、NESTP=H1：H4 の押しの先がダウの点になったら H1 を数え直す。動いている途中の点では数え直さない）。入りは変わらない。
# (v1) 1/1 mknestp: あなた「その定義（H4 の押しの先ができたら H1 を数え直す）でチャートを出して。4 時間と 1 時間を照らし合わせて見る」。H1 の印は新しい数え（vcore の NESTP=H1）。
#  選び results/sel_htf_20270101.json（wavecls/h1nestp.py の結果）。ボタンは数えの組（-DW-）。
# (from mkpb) 1/1 mkpb: あなた「ボタンを押していくだけなので、気になる所を 50 件ぐらい上げて」（波の数え：短い押しが 2 波・4 波になった所）。選び results/sel_htf_20270101.json（wavecls/h1pb.py）。
#  H1 の印は今の数え。見てほしい押しに「ここ」の印。ボタンは数えの組（-DW-）。
# (from mkstage) 1/1 mkstage: あなた「26 件をチャートで見る」（review66 ②：根拠の H1 TL の 2 点目の後に H1 で逆の 1・2・3 波以上まで来ていた入り）。選び results/sel_pb_20270101.json。
# (from mkgentle) 1/1 mkgentle: あなた「良かった 24 件（急な線が割れた後の古い緩い線 × H1 が逆に転換）のチャートを見て、それでいいなら消すのは難しい。まず見たい」。選び results/sel_pb_20270101.json（review65、tlfam6）。
#  触れた古い緩い線＋割れた急な線（割れた所まで）を描く。
# (from mktl12) 1/1 mktl12: あなた「① H1 の TL の 2 点が近すぎる、からやっていこう」。review61 の選び（results/sel_pb_20270101.json）：C1 2 点の間 12 時間未満の H1 TL だけが根拠で消える入り（全部）・C2 12〜24 時間で残る入り（各通貨 2）。
#  H1 の印は今の数え。根拠の線は触れた時の線＋触れた後に届いた線（grlate）。右の欄に H1 の TL の 2 点の間。
# (from mkh46) 1/1 mkh46: あなた「数え変えた版（案 1）の H1 4 波の入りと H1 6 波の入りを、いろんなパターン出して（差分を見たい）」。H1 の印は案 1（MAH=H1・MAHF=1、h1hold2.json）。
#  今の 6 通貨の枝（カット 1・2 の後、br6）から各通貨 4 波いい 2・4 波悪い 2・6 波いい 2・6 波悪い 2（A2 プラス／マイナス、年に散らす）。ボタンは 完璧・微妙・いらない・その他。
# (from mkhold) 12/31 mkhold: あなた「（MA がクロスしている間は数え直さない）一回数え直して、チャートも見たい。1 時間足だけで」。チャートの H1 の印は新しい数え（vcore の MAH=H1）。
#  今の 6 通貨の枝（カット 1・2 の後、br6）から各通貨 N1 今 4 波 → 新しく 6 波以上 3・N2 今 1・2 波 → 新しく 6 波以上 3・N3 新しい数えでも 4 波 2。見てほしい所はこの回の項目だけ。ボタンは波の数えの確認（QA.dw）。
# (from mkh4w) 12/31 mkh4w: あなた「こんなに（H1）4 波が悪いのかチャートで見たい」。今の 6 通貨の枝（カット 1・2 の後、br6）で H1 4 波の入りから、各通貨 A2 プラス 5・マイナス 5。ページの今の項目は残して足す。使い方：python3 mkh4w.py AUDJPY
# (from mkbr2) 12/31 mkbr2: あなた「ユーロドル以外の通貨を見ていきたい。今の 900 件ぐらいのいろんな勝ち負けを見たい」。今の 6 通貨の残り 5 通貨（AUDJPY・GBPJPY・CADJPY・EURJPY・USDCHF）の枝から各 B1 いい 5・B2 悪い 5。使い方：python3 mkbr2.py AUDJPY
# (from mkbr) 12/31 mkbr: あなた「アーティファクトに残ってるやつは全部消していい（データは保存）。良かったやつと悪かったやつの差を見ていく。今挙げた候補も付けて」。ユーロドルの枝（H4 4・6 波 × H1 クロス済み × 押し 2 回目以上、カット 1・2 の後、review45 の 124 件）から B1 いい 10・B2 悪い 10。候補 3 つと H1 4 波を各入りに書く。
# (from mktlb) 12/31 mktlb: あなた「（TL は越えても差がなかったが）それでも見たい。チャート見るわ、いいやつと悪いやつ出してくれる？割れてるやつで」。ユーロドルの段 2（H4 自分の向き 4・6 波、カット 1 の後）で根拠に TL があり、触れた後〜入るまでに H1 の終値で TL の向こうに閉じた入り（review42 と同じ）。
#  T1 いい（2R 届いた）10 件・T2 悪い（届かず）10 件、年に散らす。印：最初に終値で越えた H1 の足。
# (from mkhz) 12/31 mkhz: あなた「OK、境目の入り 10 件で表示して」。ユーロドル（ページに出せる通貨）の段 2（H4 自分の向き 4・6 波、カット 1 の後）で根拠に水平線がある入り。触れた 1 時間前〜入るまでに、H1 ではなく M15 の終値で線の向こうに閉じたか（review40 WIN=touch と同じ）。
#  Z1 終値で越えた（0〜0.5 ATR4、境目に近い）10 件・Z2 越えていない（ヒゲが線に届いた〜越えた 0.1 まで）10 件。各組 2R 届いた 5・届かず 5、年に散らす。
# (from mkgu) 12/31 mkgu: あなた「（GBPUSD の）いいトレードも、悪いトレードも見てみよう」「1番だけ一回やってみよう」。10 通貨の枝（H4 4・6波 × H1 押し 2 回目以上、外す 1 番の後）の GBPUSD から、A2（+1.5R から H1 でトレーリング）で +2R 以上 10 件・−1R（損切り）10 件、年に散らす。
# (from mkh7) 12/31 mkh7: あなた「おけ、これ（H4 4波・6波 × H1 押し 2 回目以上）の H1 7波以上をチャートにして」。外す 1 番の後。各通貨の全部（ユーロドル 18・AUDUSD 23）。
# (from mkg3) 12/31 mkg3: H1 の TL だけ × 開き 3 以上
#  ページで出せるユーロドル（eu21c）・AUDUSD（au21c）の全部の入り（dup==1）から、H1 の TL だけ × 20 と 75 の開き 3 以上。各通貨 届いた 5・届かず 5（年に散らす）。
#  作りは mkaud.py と同じ。使い方：python3 mkg3.py EURUSD|AUDUSD
os.environ['SYM'] = SYM_; os.environ.pop('NESTP', None)   # 12/30 AUDUSD（あなた「強いところと弱いところ、ちゃんとカウントできているか見たい」）
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 LINESW=1 BOTRESET=1 NOBLOCK=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
import pandas as pd, sys, collections
sys.path.insert(0, '/home/user/trade-app/research/studies/entry_review/waves'); import pagetime, vnow
ER = '/home/user/trade-app/research/studies/entry_review'
src = open(f'{ER}/wavecls/mkbot.py').read(); exec('def waves' + src.split('def waves')[1].split('lname = ')[0])
dts = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d %H:%M')
A=None

R_ = f'{ER}/results/' + {'EURUSD': 'eu21c', 'AUDUSD': 'au21c', 'GBPUSD': 'gu21', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'CADJPY': 'cj21', 'EURJPY': 'ej21', 'USDCHF': 'uf21'}[SYM_]
A = json.load(open(f'{R_}/all.json')); HS = json.load(open(f'{R_}/h1state.json'))
LN = collections.defaultdict(list)
for e in A:
    for z in e['hk'].split('・'):
        if z not in LN[(e['te'], e['v'])]: LN[(e['te'], e['v'])].append(z)
wvn = lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= 6 else ('7波以上' if s['n'] % 2 else '8波以上')
w = lambda e, tf: wvn(e['lab'].get(tf, {}).get('own'))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
PX = json.load(open(f'{R_}/h1pbx.json')); P2X = json.load(open(f'{R_}/h1pbx3.json')); kx = lambda e: f"{e['t0']},{e['te']},{e['v']}"
LB = {(x['te'], x['v']): x for x in json.load(open(f'{R_}/labels.json'))}
ew4 = lambda e: ((LB.get((e['te'], e['v'])) or {}).get('ew') or {}).get('H4', {}).get('own') or {}
pbn = lambda e: 0 if not e['ma'].get('x') else (P2X[kx(e)]['pba2'] if kx(e) in P2X else (e['ma'].get('pba') or 0))
pbk = lambda e: 'クロス前' if not e['ma'].get('x') else ('1' if pbn(e) <= 1 else '2' if pbn(e) == 2 else '3+')
wvk = lambda e, tf: (lambda n: None if not n else n if n < 5 else 5)(own(e, tf))
def lt(e):
    ks = e['hk'].split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    return 'TL' if len(tl) == len(ks) else ('hz' if not tl else 'both')
def lt2(e):
    ks = e['hk'].split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    return len(tl) == len(ks) and {k.split()[-1] for k in tl} == {'H1'}
gp = lambda e: (HS.get(f"{e['te']},{e['v']}") or {}).get('gap') or 0
import numpy as np; _m = pd.read_pickle(f'/tmp/claude-0/s/784052288241/scratchpad/{SYM_}_long_server.pkl'); sys.path.insert(0, '/tmp/claude-0/s/784052288241/scratchpad'); from rvlib import server_to_jst_min
BR = json.load(open(f'{ER}/results/br6_20261231.json')).get({'EURUSD': 'ユーロドル'}.get(SYM_, SYM_), {})
SEL = json.load(open(f'{ER}/results/sel_pb4_20270101.json'))[SYM_]; GL = json.load(open(f'{R_}/grlate.json'))
E = [e for e in A if e['dup'] == 1 and f"{e['te']},{e['v']}" in SEL]
for e in E:
    for x in GL.get(f"{e['te']},{e['v']}", []): e['gx'] = (e.get('gx') or []) + [dict(x, k=x['k'] + '（後で届いた）')]
for e in E: e['_c'] = (BR.get(f"{e['te']},{e['v']}") or {}).get('c') or []; e['_r2'] = (BR.get(f"{e['te']},{e['v']}") or {}).get('r2')
print('枝（カット 1・2 の後）', len(E), '2R', sum(e['mfe'] >= 2 for e in E))
ok = lambda e: e['_r2'] is not None and e['_r2'] > 0; ng = lambda e: e['_r2'] is not None and e['_r2'] <= 0
GRP = ('あなたの線と同じ', 'あなたの線と違う', '線が入りの前に割れた', '線が入りの時まだ割れていない', '線が引けない')
G = [(g, [e for e in E if SEL[f"{e['te']},{e['v']}"][0] == g]) for g in GRP]
NPG = {'N1': 3, 'N2': 3, 'N3': 2}
def pick(L, n):
    L = sorted(L, key=lambda e: e['te']); return L if len(L) <= n else [L[round(i * (len(L) - 1) / (n - 1))] for i in range(n)]
import numpy as np
_m = pd.read_pickle(f'/tmp/claude-0/s/784052288241/scratchpad/{SYM_}_long_server.pkl'); sys.path.insert(0, '/tmp/claude-0/s/784052288241/scratchpad'); from rvlib import server_to_jst_min
_H1 = _m.resample('1h').agg({'c': 'last'}).dropna(); _H1J = np.asarray(server_to_jst_min(pd.DatetimeIndex(_H1.index))) + 60; _M20 = _H1.c.rolling(20).mean().values
_X = _m.resample('15min').agg({'h': 'max', 'l': 'min'}).dropna(); _XJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(_X.index))); _XH, _XL = _X.h.values, _X.l.values
def start(g, t0):   # 12/29 (user: 「根拠の水平線は起点となったところから横に引っ張って。前も言ってる」): the bar that made the level
    if g.get('hi'): return g['hi']
    if g.get('first'): return g['first']
    if g.get('t1') and g.get('t2'):   # ダブルのネック: the high (or low) between the two bottoms at that price
        a, b = _XJ.searchsorted(g['t1'] - 4 * 1440), _XJ.searchsorted(g['t2'], 'right'); d = np.minimum(abs(_XH[a:b] - g['p']), abs(_XL[a:b] - g['p']))
        if b > a: ex = np.nonzero(d < 1.5e-5)[0]; return int(_XJ[a + (int(ex[-1]) if len(ex) else int(d.argmin()))])   # the last bar at the neck price before the 2nd bottom (found in the check: the neck can come before t1)
        return g['t1']
    return g.get('ev') or t0 - 2 * 1440
def wavesW(te, v):   # waves() + W1 (12/29 user: 「時間足ごとに、切り替えたらその時間足のカウントの場所」)
    now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = []
    for vv in (v, -v):
        mv = [m for m in S['W1'] if m['vw'] == vv]; k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])
        for m in mv[k0:]:
            nd = ''.join(c for c in m['txt'] if c.isdigit()); hl = -vv if m['txt'] == '起点' else (vv if int(nd) % 2 else -vv)
            M.append(dict(t=int(m['t'] if pagetime.usdst(m['t']) else m['t'] + 60), p=float(m['p']), txt='起点' if m['txt'] == '起点' else nd + ('?' if 'なら' in m['txt'] else ''), vw=vv, tf='W1', w=1, hl=hl))
    M += waves(te, v)
    for mk in M:   # 12/29 (found checking the positions): in winter time a wave mark came one H1 bar late; put each mark on the bar whose high/low is its price
        if mk['tf'] not in _TB: continue
        J, H, L = _TB[mk['tf']]
        for sh in (0, -60, 60):
            k = J.searchsorted(mk['t'] + sh)
            if k < len(J) and J[k] == mk['t'] + sh and (abs(H[k] - mk['p']) < 1.5e-5 or abs(L[k] - mk['p']) < 1.5e-5): mk['t'] += sh; break
    return M
_TB = {}
for _tf, _r in (('H1', '1h'), ('H4', '4h'), ('D1', '1D')):   # 12/30 D1 too (half the D1 marks were 60 min early in winter time)
    _Y = _m.resample(_r).agg({'h': 'max', 'l': 'min'}).dropna(); _TB[_tf] = (np.asarray(server_to_jst_min(pd.DatetimeIndex(_Y.index))), _Y.h.values, _Y.l.values)
import numpy as np
def glns(gx, t0, tend):
    L = []
    for g in gx or []:
        tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'
        if 'p1' in g: L.append(dict(n=len(L) + 1, k='old', lab=g['k'], tf=tf, ta=g['t1'], pa=g['p1'], tb=g['t2'], pb=g['p2'], t0=g['t1'], t1=int(tend), br=0))
        else: ts = int(start(g, t0)); L.append(dict(n=len(L) + 1, k='hz', lab=f"{g['k']} {g['p']:.5f}", tf='H4', ta=ts, pa=g['p'], tb=int(tend), pb=g['p'], t0=ts, t1=int(tend), br=0))
    return L


# 1/1 mka35: あなた「A3 と A5 のチャートで見てもらいたいやつを先に作ってほしい」。
#  A5（CKA5 ではなく -DWA5-）：決めた数え（案 1）と、上の時間足の高値を実体で抜けたら下の数えを終わる数え（案 2、HEND）。入りの時点で H1・H4・日足の数えが変わった所だけ。
#  A3（-CKA3-）：線を入りの向きで分けた（TLDIR）＋ H1 の線は H1 のダウが入りの向きの時だけ（H1DOW）。1 年（EURUSD 2005・AUDJPY 2023）で、前は入らず今は入る所・前は入って今は入らない所。
T3 = 'D1,H4,H1'
DEC = dict(NESTP=T3, MBTF=T3, MB4='7', MB4TF=T3, NBR=T3, KDN=T3, KDTF='W1,D1,H4,H1', WK='2', WKTF=T3, WKV='2', PEND=T3)
def env(d):
    for k in list(DEC) + ['HEND']: os.environ.pop(k, None)
    os.environ.update(d)
import vcore
TFN = {'D1': '日足', 'H4': 'H4', 'H1': 'H1'}
def wn(s): return '数えなし' if not s else f"{s['n']}波（{'押し' if s['ph'] == '押し' else '推進'}）"
pt = lambda t: int(t if pagetime.usdst(t) else t + 60)
def emarks(e):
    v, t0 = e['v'], e['t0']; nk = e['nk']; bt = '底' if v > 0 else '山'
    M = [dict(t=int(t0) - 15, p=round(e['lv'], 5), txt='触れた', tf='M15', hl=-v), dict(t=int(e['te']) - 15, p=round(e['px'], 5), txt='入る', tf='M15', hl=v), dict(t=nk['tb'] - 15, p=round(nk['pb'], 5), txt=bt, tf='M15', hl=-v)]
    if nk.get('t1'): M.append(dict(t=nk['t1'] - 15, p=round(nk['p1'], 5), txt=f'1 つ目の{bt}', tf='M15', hl=-v))
    M.append(dict(t=nk['tn'] - 15, p=round(nk['pn'], 5), txt=('ネックの' if nk['k'] == 'db' else '出入口の') + ('山' if v > 0 else '谷'), tf='M15', hl=v))
    return M
def elns(e, tend):
    nk = e['nk']; nmk = 'ネック' if nk['k'] == 'db' else '出入口'
    return [dict(k='hz', lab=nmk, tf='M15', ta=nk['tn'] - 15, pa=nk['pn'], tb=tend, pb=nk['pn'], t0=nk['tn'] - 15, t1=tend, br=0),
            dict(k='hz', lab='損切り', tf='M15', ta=int(e['te']) - 15, pa=e['sl'], tb=tend, pb=e['sl'], t0=int(e['te']) - 15, t1=tend, br=0)]
res = lambda e: '2R 届いた' if e['mfe'] >= 2 else f"2R 届かず（最大 {e['mfe']:.1f}R）"
dn = lambda x: '入りの向き' if x == 1 else '逆向き' if x == -1 else '—'
out = []; n = 0
def base_item(e, g, tfshow):
    global n; n += 1; v = e['v']; tend = int(e['te'] + 6 * 60); it = item3(n, e); it['t'] = tend
    it['lns'] = glns(e.get('gx'), e['t0'], tend); it['marks'] = []
    return it, tend
# ---- A5
SH = _j.load(open(f'{ER}/results/sel_hend_{SYM_}_20270101.json')); AE = {f"{e['te']},{e['v']}": e for e in A}
for k, x in sorted(SH.items()):
    tfs = [tf for tf in ('D1', 'H4', 'H1') if x['old'][tf] != x['new'][tf]]
    if not tfs: continue
    e = AE[k]; v = e['v']
    for tf in tfs[:1]:
        it, tend = base_item(e, 'A5', tf)
        env(DEC); it['marks'] = wavesW(e['te'], v); env(dict(DEC, HEND=T3)); vcore.HENDLOG.clear(); g_ = wavesW(e['te'], v); ends = list(vcore.HENDLOG); env({})
        it['ghost'] = [m for m in g_ if m.get('tf') in ('W1', 'D1', 'H4', 'H1')]; it['ghostTag'] = '新'; it['abName'] = '上の時間足を実体で抜けたら数え終わり'; it['n1'] = '今の数え'
        win = {'H1': 20, 'H4': 60, 'D1': 400}[tf] * 1440
        EZ = [z for z in ends if z['tf'] == tf and e['te'] - win <= z['tb'] <= e['te']][-3:]   # only the ends on the chart near the entry (latest 3)
        ex = []
        for z in EZ:
            ht = z['htf'] if z['htf'] != 'W1' else 'D1'; hn = TFN.get(z['htf'], '週足'); vn = '買い' if z['vw'] > 0 else '売り'; hl_ = '安値' if z['vw'] > 0 else '高値'; dr = '下' if z['vw'] > 0 else '上'
            # 1/1 (user: 「どこで切り替わってるのか分からへん」): keep the ended count's own numbers in 案 2 (the page shows only marks after the last 起点), a line at the level, and words
            k0 = max([m['t'] for m in it['marks'] if m.get('tf') == tf and m.get('vw') == z['vw'] and m['txt'] == '起点' and m['t'] <= pt(z['rt'])] or [0])
            it['ghost'] += [dict(m, txt=m['txt'] + '（終わった数え）') for m in it['marks'] if m.get('tf') == tf and m.get('vw') == z['vw'] and k0 <= m['t'] <= pt(z['rt']) and not any(g['t'] == m['t'] and g.get('vw') == m['vw'] and g['txt'] == m['txt'] for g in it['ghost'])]
            it['ghost'] += [dict(t=pt(z['qt']), p=round(z['qp'], 5), txt=f"{hn}の{hl_}", tf=ht, hl=-z['vw']),
                            dict(t=pt(z['tb']), p=round(z['qp'], 5), txt=f"{hn}の実体で{dr}に抜けた → {TFN[tf]}の{vn}の数えは終わり", tf=ht, hl=-z['vw'])]
            it['lns'].append(dict(k='hz', lab=f"{hn}の{hl_}（{TFN[tf]}の{vn}の数えを終わらせる線）", tf=ht, ta=pt(z['qt']), pa=z['qp'], tb=pt(z['tb']) + 240, pb=z['qp'], t0=pt(z['qt']), t1=pt(z['tb']) + 240, br=0))
            ex.append(f"{TFN[tf]}の{vn}の数えが {z['n']} 波まで来た後（{z['n']} 波の{'高値' if z['vw'] > 0 else '安値'} {dts(pt(z['rt']))}）、{hn}の{hl_} {z['qp']:.5f}（{dts(pt(z['qt']))}）ができた。{dts(pt(z['tb']))} の{hn}の足の終値がそれを{dr}に抜けたので、{TFN[tf]}の{vn}の数えはここで終わり。{vn}の数えは、{z['n']} 波の後で一番{'安い' if z['vw'] > 0 else '高い'}所から数え直し（入りの時点の所。その後もっと{'下がる' if z['vw'] > 0 else '上がる'}と起点は動く）。逆の数えは {z['n']} 波の先から数え直し")
        it['_ex'] = '／'.join(ex) or 'この入りの近くでは終わった所がない（もっと前で終わった数えの続き）'
        it['marks'] += emarks(e); it['lns'] += elns(e, tend)
        ow = lambda s, tf: wn((s[tf] or {}).get('own')); op = lambda s, tf: wn((s[tf] or {}).get('opp'))
        side = '買い' if v > 0 else '売り'
        rows = [dict(k='見てほしい所', c=[dict(t=f"{TFN[tf]} の数え。案 1＝今の数え、案 2＝上の時間足で数えを終わらせた数え。切り替えて、案 2 の終わり方と数え直しが合っているか", s='w')]),
                dict(k='切り替わった所', c=[dict(t=it['_ex'], s='w')]),
                dict(k='入り', c=[dict(t=f"{SYM_} {dts(e['te'])} {side}（{re.sub('^M15 ', '', e['trig'])}）→ {res(e)}", s='g')]),
                dict(k='数え（入りの時）', c=[dict(t=f"{TFN[tf]} 自分の向き：案 1 {ow(x['old'], tf)} → 案 2 {ow(x['new'], tf)}。逆向き：案 1 {op(x['old'], tf)} → 案 2 {op(x['new'], tf)}", s='g')]),
                dict(k='ダウ', c=[dict(t=f"日足 {dn(e['d1'])}・H4 {dn(e['h4'])}・H1 {dn(e['h1'])}", s='g')])]
        it['id'] = f"{SYM_}-DWA5-{tf}-{pd.Timestamp(int(e['t0']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(e['t0'])
        it['ln']['tf'] = tf; it['pts'] = rows; it['mtf'] = 1; it['ln']['_'] = 0; it['q'] = it['text'] = it['kind'] = f'A5 {TFN[tf]} の数え直し'
        out.append(it)
print('A5', len(out))
# ---- A3
Y = {'EURUSD': '2005', 'AUDJPY': '2023'}[SYM_]; C1 = '/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/ct1'
B = {(e['te'], e['v']): e for e in _j.load(open(f'{C1}/{SYM_}_{Y}_1.json'))}; X = {(e['te'], e['v']): e for e in _j.load(open(f'{C1}/{SYM_}_{Y}_tdh.json'))}
CTO = _j.load(open(f'review/data/ctl_{SYM_}.json')); REF = {(r[2], r[4], round(r[3], 5), round(r[5], 5)): (tf, r[6]) for tf in CTO for r in CTO[tf]}
def refiled(e):   # grounds that were the opposite Dow's correction TL before (now filed by the entry direction)
    return [g for g in e.get('gx') or [] if 'p1' in g and (g['t1'], g['t2'], round(g['p1'], 5), round(g['p2'], 5)) in REF]
add = sorted([k for k in X if k not in B and refiled(X[k])]); lost0 = sorted([k for k in B if k not in X]); lost = [k for k in lost0 if 'H1' in B[k]['hk']]
print('A3 増えた', len([k for k in X if k not in B]), 'うち線の入れ替え', len(add), '減った', len(lost0), 'うち H1 の線', len(lost))
def pick(L, m): return L if len(L) <= m else [L[round(i * (len(L) - 1) / (m - 1))] for i in range(m)]
n3 = 0
for grp, L, D in (('A3-1 線を入りの向きで分けて、新しく入る', pick(add, 10), X), ('A3-2 H1 のダウが入りと逆なので、入らなくなる', pick(lost, 6), B)):
    for k in L:
        e = D[k]; v = e['v']; rf = refiled(e); it, tend = base_item(e, grp, 'H1')
        for L_ in it['lns']:
            if any(abs(L_['ta'] - g['t1']) < 1 and abs(L_['pa'] - g['p1']) < 1e-9 for g in rf): L_['lab'] += '（前は逆のダウの調整 TL）'
        env(DEC); it['marks'] = wavesW(e['te'], v); env({})
        it['marks'] += emarks(e); it['lns'] += elns(e, tend)
        for j, L_ in enumerate(it['lns']): L_['n'] = j + 1
        tf = (rf[0]['k'].split()[-1] if rf else e['line'].split()[-1]) if grp.startswith('A3-1') else 'H1'
        tf = tf if tf in ('H1', 'H4', 'D1') else 'H4'; side = '買い' if v > 0 else '売り'
        why = (f"根拠の線 {'・'.join(g['k'] for g in rf) or e['hk']} は、前は逆のダウの調整 TL に入っていて、{side}の根拠に使っていなかった。入りの向き（{side}）で見ると推進 TL なので、今回は根拠にする"
               if grp.startswith('A3-1') else f"根拠が H1 の線で、入りの時の H1 のダウが{side}の向きではない（逆か、まだない）ので、今回は入らない")
        rows = [dict(k='組', c=[dict(t=grp, s='w')]), dict(k='見てほしい所', c=[dict(t=why + '。この入りは要る？', s='w')]),
                dict(k='入り', c=[dict(t=f"{SYM_} {dts(e['te'])} {side}（{re.sub('^M15 ', '', e['trig'])}）、根拠 {e['hk']} → {res(e)}", s='g')]),
                dict(k='ダウ', c=[dict(t=f"日足 {dn(e['d1'])}・H4 {dn(e['h4'])}・H1 {dn(e['h1'])}", s='g')])]
        it['id'] = f"{SYM_}-CKA3-{pd.Timestamp(int(e['t0']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(e['t0'])
        it['ln']['tf'] = tf; it['pts'] = rows; it['mtf'] = 1; it['ln']['_'] = 0; it['q'] = it['text'] = it['kind'] = grp
        out.append(it); n3 += 1
print('A3', n3)
_f = f'review/data/check_{SYM_}.json'; _d = json.load(open(_f)); import shutil; shutil.copy(_f, f'{ER}/results/page_backup_20261231/check_{SYM_}_before_a35.json')
_d['look'] = out + [x for x in _d['look'] if '-PB' in x['id']]; json.dump(_d, open(_f, 'w'), ensure_ascii=False)
json.dump(out, open(f'{ER}/results/chk_a35_' + SYM_ + '_20270101.json', 'w'), ensure_ascii=False); print('出す', len(out), len(set(x['id'] for x in out)), '残した前の回', len(_d['look']) - len(out))
