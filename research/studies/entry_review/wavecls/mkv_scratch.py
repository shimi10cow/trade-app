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

R_ = f'{ER}/results/' + {'EURUSD': 'eu22', 'AUDUSD': 'au22', 'GBPUSD': 'gu22', 'AUDJPY': 'aj22', 'GBPJPY': 'gj22', 'CADJPY': 'cj22', 'EURJPY': 'ej22'}[SYM_]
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

# 1/2 mksc4: あなた「4 点以上をチャートで見る」（裁量の点数：推進 TL 日足・H4 ＋2、水平線 ＋1、MA（H1 20・75 クロス後、75 の傾き）＋1、調整 TL 割れ ＋1）。
#  土台（H4 押し 4 波の EA：H1 7 波以上・H1 の TL だけの H1 5 波以降・開き 3 以上を消し、同じ足・同じ向きは 1 件、根拠は全部合わせた）の 4 点以上から。
#  選び ER/results/sel_dm_20270102.json（wavecls/sc4sel.py）。各通貨 届いた・届かず を年に散らす。入りは変わらない。
SEL = _j.load(open(f'{ER}/results/sel_dm_20270102.json'))[SYM_]
AE = {}
for e in A:
    k = f"{e['te']},{e['v']}"
    if k in SEL and e['dup'] == 1: AE[k] = e
GX = collections.defaultdict(list)
for e in A:
    k = f"{e['te']},{e['v']}"
    if k in SEL:
        for g in e.get('gx') or []:
            if not any(g.get('k') == h.get('k') and g.get('t1') == h.get('t1') and g.get('p') == h.get('p') for h in GX[k]): GX[k].append(g)
for k, s in sorted(SEL.items()):
    e = dict(AE[k]); e['gx'] = GX[k]; v = e['v']
    it, tend = base_item(e, 'DM', 'H4')
    env(dict(DEC, HEND=T3)); it['marks'] = wavesW(e['te'], v); env({})
    it['marks'] += emarks(e); it['lns'] += elns(e, tend) + [dict(x_, t1=tend) for x_ in s.get('xl', [])]
    for j, L_ in enumerate(it['lns']): L_['n'] = j + 1
    side = '買い' if v > 0 else '売り'
    pts_ = '・'.join(f"{a} {b}" for a, b in s['parts'])
    rows = [dict(k='見てほしい所', c=[dict(t=s['look'] + f" コードの数え：{pts_}。")]),
            dict(k='根拠（コード）', c=[dict(t=s['kinds'], s='g')]),
            dict(k='数え（入りの時）', c=[dict(t=f"日足 {w(e, 'D1')}・H4 {w(e, 'H4')}・H1 {w(e, 'H1')}（入りの向き）", s='g')]),
            dict(k='ダウ', c=[dict(t=f"日足 {dn(e['d1'])}・H4 {dn(e['h4'])}・H1 {dn(e['h1'])}", s='g')]),
            dict(k='入り・結果', c=[dict(t=f"{SYM_} {dts(e['te'])} {side}（{re.sub('^M15 ', '', e['trig'])}）→ {s['res']}", s='g')])]
    it['id'] = f"{SYM_}-DW{s['item']}-{pd.Timestamp(int(e['t0']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"; it['when'] = dts(e['t0'])
    it['ln']['tf'] = 'H4'; it['pts'] = rows; it['mtf'] = 1; it['ln']['_'] = 0; it['q'] = it['text'] = it['kind'] = {'V1': 'V1 TL の抜けすぎ（3 回目）', 'V2': 'V2 水平線の抜けすぎ（3 回目）', 'V3': 'V3 H1 の押しの中の急落（5 回目）', 'V4': 'V4 押し目なしの更新（3 回目）', 'V5': 'V5 追撃（3 回目）'}[s['item']]
    out.append(it)
_f = f'review/data/check_{SYM_}.json'; _d = json.load(open(_f)); import shutil, os as _o; _o.makedirs(f'{ER}/results/page_backup_20270102', exist_ok=True); shutil.copy(_f, f'{ER}/results/page_backup_20270102/check_{SYM_}_before_v3_5.json')
for _x in out:
    if '-DW' in _x['id']: _x['ln']['tf'] = 'M15'   # 1/2 (user: 「全部デフォルト15にして」): the DW items open on M15
_d['look'] = out; json.dump(_d, open(_f, 'w'), ensure_ascii=False)
json.dump(out, open(f'{ER}/results/chk_dm_' + SYM_ + '_20270102.json', 'w'), ensure_ascii=False); print('出す', len(out))

