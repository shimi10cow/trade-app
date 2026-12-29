# 12/29 EURUSD-DWM-* items (user: 「H1 の数えを、点を振って直したい」「H4 も日足のカウントも確認したい。時間足を切り替えた時に点が出て、変更できるように」「100 件ぐらい」):
#  the same 100 entries as the H43 set; at the entry moment, the as-known-then counts (vnow) of D1 / H4 / H1, both views, each point tied to its TF
#  (the page shows a TF's points only on that TF; drag / delete / add as in the DW checks). H1 marks are put on the bar whose high/low is their price.
import json, sys, re, numpy as np, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
sys.path.insert(0, f'{ER}/waves'); sys.path.insert(0, SP); import vnow, pagetime; from rvlib import server_to_jst_min
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); TB = {}
for tf, r in (('H1', '1h'), ('H4', '4h'), ('D1', '1D')):
    Y = m.resample(r).agg({'h': 'max', 'l': 'min'}).dropna(); TB[tf] = (np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))), Y.h.values, Y.l.values)
def marks(te, v):
    now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = []
    for tf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        for vv in (v, -v):
            mv = [x for x in S[tf] if x['vw'] == vv]
            k0 = max([j for j, x in enumerate(mv) if x['txt'] == '起点' and x['t'] >= te - days * 1440] or [max([j for j, x in enumerate(mv) if x['txt'] == '起点'] or [0])])
            for x in mv[k0:]:
                nd = ''.join(c for c in x['txt'] if c.isdigit())
                M.append(dict(t=int(x['t'] if pagetime.usdst(x['t']) else x['t'] + 60), p=float(x['p']), txt='起点' if x['txt'] == '起点' else nd + ('?' if 'なら' in x['txt'] else ''), vw=vv, tf=tf))
    for mk in M:
        if mk['tf'] not in TB: continue
        J, H, L = TB[mk['tf']]
        # 12/29 (user: 「丸がチャートとずれてる」): put every mark on the start of the bar (of its TF) whose high/low is its price — H4 / D1 marks were 1 h inside the bar
        k0 = J.searchsorted(mk['t'], 'right') - 1
        for k in (k0, k0 - 1, k0 + 1):
            if 0 <= k < len(J) and abs(J[k] - mk['t']) <= 1440 and (abs(H[k] - mk['p']) < 1.5e-5 or abs(L[k] - mk['p']) < 1.5e-5): mk['t'] = int(J[k]); break
    return M
H43 = json.load(open(f'{ER}/results/chk_h43_20261229.json')); out = []
for it in H43:
    v = it['s']
    te = int(it['t']) - 6 * 60   # mkh43: t = entry + 6 h
    M = marks(te, v); side = '買い' if v > 0 else '売り'
    info = [r for r in it['pts'] if r['k'] in ('入り', '波', 'H1 の MA', '根拠')]
    nh = {tf: sum(1 for mk in M if mk['tf'] == tf and mk['txt'] != '起点') for tf in ('D1', 'H4', 'H1')}
    q = ('【やること】足を 1 つずつ（日足 → 4H → 1H）切り替えて、丸（赤＝買い目線、青＝売り目線）の番号が合っているか見る。違う丸は動かす・消す、足りない所は「＋ 点を足す」、番号はメモ欄で直す。合っていれば何もしなくていい。'
         f"（この件の番号の数：日足 {nh['D1']}・4H {nh['H4']}・1H {nh['H1']}。起点しかない足は、その時点で数え直しになったばかり）"
         '紫の線＝入った時点。その時点で分かることだけで数えた点です（赤＝買い目線、青＝売り目線、「?」＝今の押し）。'
         '時間足（日足・4H・1H）を切り替えると、その足の点が出ます。違う点は動かす・消す・足す。直近の見えている所だけで大丈夫。')
    out.append({'id': it['id'].replace('-H43', '-DWM'), 't': te, 's': v, 'when': it['when'], 'kind': '波の数え（日足・4H・1H）', 'q': q, 'text': 'この時点の数え',
                'items': [], 'marks': M, 'lns': [], 'mtf': 1, 'pts': [{'k': '質問', 'c': [{'t': q, 's': 'w'}]}] + info,
                'ln': {'ta': te, 'pa': 0, 'tb': te, 'pb': 0, 't0': te, 't1': te, 'br': 0, 'pk': '-', 'tf': 'H1', 'dow': True, 'span': 12}})
json.dump(out, open(f'{ER}/results/chk_dwm_20261229.json', 'w'), ensure_ascii=False)
print(len(out), 'points', sum(len(x['marks']) for x in out), {tf: sum(1 for x in out for mk in x['marks'] if mk['tf'] == tf) for tf in ('D1', 'H4', 'H1')})
