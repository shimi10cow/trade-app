"""1/2 あなた（2 回目の答えの後）「V1 は切るものを見る。V2 は、買いなら安値・高値・安値が全部線を抜けているものは切っていい。V3・V4 は案の定義でもう一回。
V5 は、先の入りの後のそのままの M15 の切り上げの中で入っているものはいらない。ダブルボトムなどを作っているものは入っていい」。切るもの 6〜7 件と、切らない（微妙な）もの 3〜4 件ずつ。
V1（TL）：切る＝H1 の押しの始まりから入りまでで、ヒゲ 0.6 ATR4 以上 かつ 線の向こうで閉じた M15 20 本以上。微妙＝どちらか片方だけ。
V2（水平線）：M15（0.3 ATR4 のジグザグ）の、底・その前の山・その前の谷の 3 つが全部、線の向こう（買いなら線より下）→ 切る。微妙＝3 つのうち 2 つ。
V3：H1 の押し（触れる前 5 日の一番高い所から）の中に 4 時間で 2 ATR4 以上の急落があり、急落の安値の後、入りまでに H1 の安値の切り上げ（0.5 ATR4 のジグザグで決まった谷が急落の安値より上）がない → 切る。微妙＝切り上げがあるもの。
V4：ダウ転換、ネックから底まで M15 がまっすぐ、ネック − 底 1 ATR4 以上、H1 の調整 TL が引けない → 切る。微妙＝調整 TL が引けるもの。
V5：同じ H4 の押しで、先の入りから 72 時間以内の 2 回目。2 回目がダウ転換で、その底が先の入りの値段より上（先の入りの後の、そのままの切り上げの中）→ 切る。
    2 回目がダブルボトム（トップ）、または底が先の入りの値段より下（一度戻って作り直した）→ 残す。
前に出した入りは全部除く。7 通貨。読むだけ（成績は出さない）。"""
import runpy, json, os, shutil, pickle, collections, glob
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, ks, h4n, dn, n = G['L'], G['ks'], G['h4n'], G['dn'], G['n']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'; PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
R7 = {(r['_s'], r['te'], r['v']): r for r in pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/R7.pkl', 'rb'))}
key = lambda e: (e['_s'], e['te'], e['v'])
shown = set()
for f in glob.glob('results/sel_dm_20270102*.json'):
    for s, S in json.load(open(f)).items():
        for k in S: te, v = k.split(','); shown.add((s, int(te), int(v)))
def zz(h, l, z):
    P = []; d = 0; eh, el = h[0], l[0]; hi_i = lo_i = 0
    for k in range(1, len(h)):
        if d >= 0 and h[k] >= eh: eh, hi_i = h[k], k
        if d <= 0 and l[k] <= el: el, lo_i = l[k], k
        if d >= 0 and eh - l[k] >= z and hi_i < k or (d == 0 and eh - l[k] >= z): P.append((1, hi_i, eh)); d = -1; el, lo_i = l[k], k
        elif d <= 0 and h[k] - el >= z and lo_i < k or (d == 0 and h[k] - el >= z): P.append((-1, lo_i, el)); d = 1; eh, hi_i = h[k], k
    return P
tm = lambda ix: np.asarray((ix - pd.Timestamp(0)) // pd.Timedelta('1min'), dtype=np.int64)
C = collections.defaultdict(list)   # 組 → [(切る?, e, 情報)]
for s in PG:
    raw = pd.read_pickle(f'{SP}{s}_long_server.pkl'); M = raw.resample('15min').agg({'h': 'max', 'l': 'min'}).dropna(); H1 = raw.resample('1h').agg({'h': 'max', 'l': 'min'}).dropna()
    for e in [e for e in L if e['_s'] == s]:
        nk = e.get('nk') or {}
        if nk.get('pn') is None or nk.get('pb') is None: continue
        v = e['v']; a4 = e['a4']; col = M.h.values if v > 0 else M.l.values; idx = None
        for o in (pd.Timedelta('-6h15min'), pd.Timedelta('-7h15min')):
            ix = M.index - o; j = ix.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s'))
            if j < len(col) and abs(col[j] - nk['pn']) < 1e-7: idx = ix; off = o; break
        if idx is None: continue
        r = R7.get(key(e)); ixh = H1.index - off + pd.Timedelta('15min')
        MH = M.h.values if v > 0 else -M.l.values; ML = M.l.values if v > 0 else -M.h.values
        if r:
            if r['_k'] == 'TL':
                a_, b_ = r['_w'] >= 0.6, r['_n'] >= 20
                if a_ or b_: C['V1'].append((a_ and b_, e, f"ヒゲ {r['_w']:.2f} ATR4・閉じた M15 {r['_n']} 本", r))
            else:
                i0 = idx.searchsorted(pd.Timestamp(r['_ts'] * 60, unit='s')); i1 = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
                if i1 - i0 > 3:
                    Z = zz(MH[i0:i1], ML[i0:i1], 0.3 * a4); lvv = v * e['lv']
                    hs = [p for p in Z if p[0] == 1]; ls_ = [p for p in Z if p[0] == -1 and p[1] < (hs[-1][1] if hs else 0)]
                    if hs and ls_:
                        three = [v * nk['pb'] < lvv, hs[-1][2] < lvv, ls_[-1][2] < lvv]; k3 = sum(three)
                        if k3 >= 2: C['V2'].append((k3 == 3, e, f"底・前の山・前の谷のうち {k3} つが線の向こう（底 {'○' if three[0] else '×'}・山 {'○' if three[1] else '×'}・谷 {'○' if three[2] else '×'}）", r))
        t0 = pd.Timestamp(e['t0'] * 60, unit='s'); j0 = ixh.searchsorted(t0 - pd.Timedelta(days=5)); je = ixh.searchsorted(pd.Timestamp(e['te'] * 60, unit='s'))
        hh = (H1.h.values if v > 0 else -H1.l.values)[j0:je]; ll = (H1.l.values if v > 0 else -H1.h.values)[j0:je]
        if len(hh) > 8:
            im = int(np.argmax(hh)); dr = [(max(hh[max(im, k - 4):k + 1]) - ll[k]) / a4 for k in range(im, len(hh))]
            if dr and max(dr) >= 2:
                kx = int(np.argmax(dr)) + im; kl = kx + int(np.argmin(ll[kx:kx + 6])); clo = ll[kl]
                Z = zz(hh[kl:], ll[kl:], 0.5 * a4); hl = [p for p in Z if p[0] == -1 and p[1] > 0 and p[2] > clo]
                C['V3'].append((not hl, e, f"{str(ixh[j0 + kx])[:16]} までの 4 時間で {max(dr):.1f} ATR4 の急落、その後 入りまでに H1 の安値の切り上げ {'なし' if not hl else 'あり'}", dict(_ts=int(tm(ixh[j0 + kl:j0 + kl + 1])[0]), _ps=float(v * clo), lab='急落の安値')))
        if 'ダウ転換' in e['trig'] and nk.get('k') == 'dow':
            i0 = idx.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s')); i1 = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
            fall = v * (nk['pn'] - nk['pb']) / a4
            if i1 - i0 > 2 and fall >= 1.0 and len([p for p in zz(MH[i0:i1], ML[i0:i1], 0.3 * a4) if 0 < p[1] < i1 - i0 - 1]) <= 1:
                C['V4'].append((not e['l3']['has'], e, f"ネックから底まで M15 がまっすぐ、ネック − 底 {fall:.1f} ATR4、H1 の調整 TL {'なし' if not e['l3']['has'] else 'あり'}", None))
byh = collections.defaultdict(list)
for e in L: byh[(e['_s'], e['v'], ((e['lab'].get('H4') or {}).get('own') or {}).get('org'))].append(e)
for g, Y in byh.items():
    if g[0] not in PG: continue
    Y.sort(key=lambda e: e['te'])
    for a, b in zip(Y, Y[1:]):
        if not (0 < b['te'] - a['te'] <= 72 * 60) or not (b.get('nk') or {}).get('pb'): continue
        cont = 'ダウ転換' in b['trig'] and b['nk'].get('k') == 'dow' and b['v'] * (b['nk']['pb'] - a['px']) > 0
        C['V5'].append((cont, b, f"先の入り {str(pd.Timestamp(a['te'] * 60, unit='s'))[:16]}（{a['trig'].replace('M15 ', '')}）、2 回目は {b['trig'].replace('M15 ', '')}、2 回目の底は先の入りの値段より {'上（そのままの切り上げの中）' if b['v'] * (b['nk']['pb'] - a['px']) > 0 else '下（一度戻った）'}", a))
for g in C: print(g, '候補', len(C[g]), '切る', sum(1 for x in C[g] if x[0]))
used = set(shown)
def pick(X, m):
    X = [x for x in X if key(x[1]) not in used]; X.sort(key=lambda x: x[1]['te'])
    S = [X[round(i * (len(X) - 1) / max(1, m - 1))] for i in range(m)] if len(X) >= m else X
    S = list({key(x[1]): x for x in S}.values())
    for x in S: used.add(key(x[1]))
    return S
NC = {'V1': 6, 'V2': 6, 'V3': 6, 'V4': 7, 'V5': 6}
GR = {g: pick([x for x in C[g] if x[0]], NC[g]) + pick([x for x in C[g] if not x[0]], 10 - NC[g]) for g in ['V1', 'V2', 'V3', 'V4', 'V5']}
NM = {'V1': 'TL の抜けすぎ', 'V2': '水平線の抜けすぎ', 'V3': 'H1 の押しの中の急落', 'V4': '押し目なしの更新', 'V5': '追撃'}
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_v3rd.json'): shutil.copy(p, 'results/sel_dm_20270102_before_v3rd.json')
o2 = {s: {} for s in PG}
for g, S in GR.items():
    for cut, e, info, r in S:
        xl = []
        if g in ('V1', 'V2') and r: xl = [dict(k='hz', lab='H1 の押しの始まり', tf='H1', ta=r['_ts'], pa=r['_ps'], tb=e['te'], pb=r['_ps'], t0=r['_ts'], br=0)]
        if g == 'V2': xl.append(dict(k='hz', lab='私が測った線の位置', tf='M15', ta=(r or {}).get('_ts', e['t0']), pa=float(e['lv']), tb=e['te'], pb=float(e['lv']), t0=(r or {}).get('_ts', e['t0']), br=0))
        if g == 'V3': xl = [dict(k='hz', lab=r['lab'], tf='H1', ta=r['_ts'], pa=r['_ps'], tb=e['te'], pb=r['_ps'], t0=r['_ts'], br=0)]
        if g == 'V5': xl = [dict(k='hz', lab=f"先の入り（{r['trig'].replace('M15 ', '')}）", tf='M15', ta=r['te'], pa=r['px'], tb=e['te'], pb=r['px'], t0=r['te'], br=0)]
        look = f"{g}（{NM[g]}、3 回目）：{info}。この決め方だと「{'切る' if cut else '残す'}」。合っているか。"
        o2[e['_s']][f"{e['te']},{e['v']}"] = dict(score=0, item=g, xl=xl, look=look, parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']],
                                                  kinds='・'.join(sorted(ks(e))), res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
    print(g, len(S), '切る', sum(1 for x in S if x[0]))
json.dump(o2, open(p, 'w'), ensure_ascii=False, indent=1)
