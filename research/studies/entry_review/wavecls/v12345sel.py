"""1/2 あなた（V1〜V4 のチャートを見た後）「定義を直して V1〜V4 を出し直して、追撃の V5 も。成績はいらない、チャートだけ」:
V1・V2：見る高値は合っている（H1 の押しの始まりから入りまで）。あなたの答えでは、抜けすぎは線の向こうで閉じた M15 が多い（31・39・16・15 本）、OK は 19 本まで。
  → 微妙な所＝向こうで閉じた本数 12〜30 本（前に出した 20 件は除く）。
V3（お手本 GBPJPY 2026-08-20「H1 のダウが拾えず、切り下げもなく、H1 レベルでストンと落ちている」）：
  H1 の押しの始まり＝触れる前 5 日の H1 の一番高い所（買い、売りは一番安い所）。そこから底までが 2 ATR4 以上で、
  その間に H1 の山（0.5 ATR4 のジグザグ）が 1 つもない（切り下げなしで落ちてきた）。
V4（あなた：何の押し目もなく上昇してきて反発、結局安値更新で入っていて、波が長いので損切り幅が広い。M15 の押し安値がある・ダブルトップは対象外）：
  ダウ転換の入りで、ネックから底まで M15 の山も谷もない（0.3 ATR4 のジグザグ、まっすぐ落ちた）、かつ ネック − 底 が 1 ATR4 以上。
V5（追撃）：同じ H4 の押し（H4 の起点が同じ）で、先の入りから 72 時間以内の 2 回目の入り。先の入りより悪い値段 5 件、ほぼ同じ値段（±0.3 ATR4）5 件。先の入りを線で描く。
各 10 件、7 通貨、届いた・届かずは気にせず、前に出した入りは除く。読むだけ。"""
import runpy, json, os, shutil, pickle, collections
import numpy as np, pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, ks, h4n, dn, n = G['L'], G['ks'], G['h4n'], G['dn'], G['n']
SP = '/tmp/claude-0/s/784052288241/scratchpad/'; PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
R7 = {(r['_s'], r['te'], r['v']): r for r in pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/R7.pkl', 'rb'))}
key = lambda e: (e['_s'], e['te'], e['v'])
shown = set()
for f in ('results/sel_dm_20270102.json',):
    for s, S in json.load(open(f)).items():
        for k in S: te, v = k.split(','); shown.add((s, int(te), int(v)))
zig = runpy.run_path('wavecls/v1234sel.py', run_name='x') if False else None
def zz(h, l, z):
    P = []; d = 0; eh, el = h[0], l[0]; hi_i = lo_i = 0
    for k in range(1, len(h)):
        if d >= 0 and h[k] >= eh: eh, hi_i = h[k], k
        if d <= 0 and l[k] <= el: el, lo_i = l[k], k
        if d >= 0 and eh - l[k] >= z and hi_i < k or (d == 0 and eh - l[k] >= z): P.append((1, hi_i, eh)); d = -1; el, lo_i = l[k], k
        elif d <= 0 and h[k] - el >= z and lo_i < k or (d == 0 and h[k] - el >= z): P.append((-1, lo_i, el)); d = 1; eh, hi_i = h[k], k
    return P
tm = lambda ix: np.asarray((ix - pd.Timestamp(0)) // pd.Timedelta('1min'), dtype=np.int64)
X3, X4 = [], []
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
        ixh = H1.index - off + pd.Timedelta('15min'); t0 = pd.Timestamp(e['t0'] * 60, unit='s')
        j0 = ixh.searchsorted(t0 - pd.Timedelta(days=5)); jb = ixh.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
        hh = (H1.h.values if v > 0 else -H1.l.values)[j0:jb]; ll = (H1.l.values if v > 0 else -H1.h.values)[j0:jb]
        if len(hh) > 5:
            im = int(np.argmax(hh)); size = (hh[im] - v * nk['pb']) / a4
            # 1/2 直し（お手本 GBPJPY 2026-08-20：8/19 に 3 時間で 2.9 ATR4 落ちた）：押しの中に、4 時間で 2 ATR4 以上の急落があるか
            dr = [(max(hh[max(im, k - 4):k + 1]) - ll[k]) / a4 for k in range(im, len(hh))]; kx = int(np.argmax(dr)) + im
            if dr and max(dr) >= 2:
                X3.append((e, int(tm(ixh[j0 + im:j0 + im + 1])[0]), float(v * hh[im]), float(max(dr)), int(tm(ixh[j0 + kx:j0 + kx + 1])[0])))
        if 'ダウ転換' in e['trig'] and nk.get('k') == 'dow':
            i0 = idx.searchsorted(pd.Timestamp(nk['tn'] * 60, unit='s')); i1 = idx.searchsorted(pd.Timestamp(nk['tb'] * 60, unit='s'), 'right')
            mh = (M.h.values if v > 0 else -M.l.values)[i0:i1]; ml = (M.l.values if v > 0 else -M.h.values)[i0:i1]
            fall = v * (nk['pn'] - nk['pb']) / a4
            if len(mh) > 2 and fall >= 1.0 and len([p for p in zz(mh, ml, 0.3 * a4) if 0 < p[1] < len(mh) - 1]) <= 1:
                X4.append((e, float(fall)))
print('V3 候補', len(X3), 'V4 候補', len(X4))
# V5
byh = collections.defaultdict(list)
for e in L: byh[(e['_s'], e['v'], ((e['lab'].get('H4') or {}).get('own') or {}).get('org'))].append(e)
X5 = []
for g, Y in byh.items():
    Y.sort(key=lambda e: e['te'])
    for a, b in zip(Y, Y[1:]):
        if 0 < b['te'] - a['te'] <= 72 * 60 and g[0] in PG: X5.append((b, a, b['v'] * (b['px'] - a['px']) / b['a4']))
print('V5 候補', len(X5), '悪い値段', sum(1 for x in X5 if x[2] > 0.3), 'ほぼ同じ', sum(1 for x in X5 if abs(x[2]) <= 0.3), 'よい値段', sum(1 for x in X5 if x[2] < -0.3))
used = set(shown)
def pick(X, m, kf=lambda x: x[0]):
    X = [x for x in X if key(kf(x)) not in used and kf(x)['_s'] in PG]; X.sort(key=lambda x: kf(x)['te'])
    S = [X[round(i * (len(X) - 1) / max(1, m - 1))] for i in range(m)] if len(X) >= m else X
    S = list({key(kf(x)): x for x in S}.values())
    for x in S: used.add(key(kf(x)))
    return S
V12 = [(e, R7[key(e)]) for e in L if key(e) in R7 and 12 <= R7[key(e)]['_n'] <= 30]
GR = {'V1': pick([x for x in V12 if x[1]['_k'] == 'TL'], 10), 'V2': pick([x for x in V12 if x[1]['_k'] == '水平線'], 10), 'V3': pick([x for x in X3 if x[3] < 3], 7) + pick([x for x in X3 if x[3] >= 3], 3), 'V4': pick(X4, 10),
      'V5': pick([x for x in X5 if x[2] > 0.3], 5) + pick([x for x in X5 if abs(x[2]) <= 0.3], 5)}
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_v12345.json'): shutil.copy(p, 'results/sel_dm_20270102_before_v12345.json')
o2 = {s: {} for s in PG}; ts_ = lambda t: str(pd.Timestamp(int(t) * 60, unit='s'))[:16]
for g, S in GR.items():
    for x in S:
        e = x[0]; xl = []
        if g in ('V1', 'V2'):
            r = x[1]; xl = [dict(k='hz', lab='H1 の押しの始まり', tf='H1', ta=r['_ts'], pa=r['_ps'], tb=e['te'], pb=r['_ps'], t0=r['_ts'], br=0)]
            look = f"{g}（{'TL' if g == 'V1' else '水平線'}の抜けすぎ）：H1 の押しの始まりから入りまでで、線の向こうで閉じた M15 が {r['_n']} 本、ヒゲの一番深い所 {r['_w']:.2f} ATR4。抜けすぎか。"
        elif g == 'V3':
            _, ts, ps, size, tk = x; xl = [dict(k='hz', lab='H1 の押しの始まり（触れる前 5 日の一番高い所）' if e['v'] > 0 else 'H1 の押しの始まり（触れる前 5 日の一番安い所）', tf='H1', ta=ts, pa=ps, tb=e['te'], pb=ps, t0=ts, br=0)]
            look = f"V3（H1 の押しが急）：H1 の押しの中で、{ts_(tk)} までの 4 時間で {size:.1f} ATR4 の急落（売りは急騰）。急すぎるか。"
        elif g == 'V4':
            look = f"V4（ただの更新）：ネックから底まで M15 がまっすぐ（押し目なし）、ネック − 底 {x[1]:.1f} ATR4、損切りまで {abs(e['px'] - e['sl']) / e['a4']:.1f} ATR4。ただの安値（高値）更新に見えるか。"
        else:
            a, d = x[1], x[2]; xl = [dict(k='hz', lab=f"先の入り {ts_(a['te'])}（{a['trig'].replace('M15 ', '')}）", tf='M15', ta=a['te'], pa=a['px'], tb=e['te'], pb=a['px'], t0=a['te'], br=0)]
            look = f"V5（追撃）：同じ H4 の押しで、先の入り（{ts_(a['te'])}、{a['trig'].replace('M15 ', '')}）の後の 2 回目。値段は先の入りより {'悪い' if d > 0.3 else 'ほぼ同じ' if abs(d) <= 0.3 else '良い'}（{d:+.2f} ATR4）。この追撃はいるか。"
        o2[e['_s']][f"{e['te']},{e['v']}"] = dict(score=0, item=g, xl=xl, look=look, parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']],
                                                  kinds='・'.join(sorted(ks(e))), res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
    print(g, len(S), collections.Counter(x[0]['_s'] for x in S))
json.dump(o2, open(p, 'w'), ensure_ascii=False, indent=1)
# お手本が V3 に入るか
print('GBPJPY 2026-08-20 が V3 候補に', any(x[0]['_s'] == 'GBPJPY' and ts_(x[0]['t0']).startswith('2026-08-20') for x in X3))
