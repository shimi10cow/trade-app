# 12/27 (user: 「チェックつけてほしいところを出し直して。見てほしいやつだけ」): the final list for the page from chk_wf2.json and chk_wt2.json.
#  - WF2 all (the open cells: 緩い方 × B〜E, H1・H4, lines not answered yet)
#  - WT2: lines crossed by bodies 2+ times or with candles wholly beyond (the user's 「実体で何回も」「完全に離れて戻る」), plus 6 + 6 (H4, H1) lines with one body
#    crossing only, spread over the years, to see whether one body crossing is fine. Lines already in WF2 left out.
import json, re
ER = '/home/user/trade-app/research/studies/entry_review/results'
F = json.load(open(f'{ER}/chk_wf2.json')); W = json.load(open(f'{ER}/chk_wt2.json'))
fl = {(x['ln']['tf'], x['lns'][0]['ta']) for x in F}
W = [x for x in W if (x['ln']['tf'], x['lns'][0]['ta']) not in fl]
num = lambda x, k: int(re.search(k + r' (\d+)', x['pts'][0]['c'][0]['t']).group(1))
core = [x for x in W if num(x, '実体越え') >= 2 or num(x, '足ごと離れた') >= 1]
one = [x for x in W if x not in core]
smp = []
for tf in ('H4', 'H1'):
    Y = [x for x in one if x['ln']['tf'] == tf]; st = max(1, len(Y) // 6); smp += Y[::st][:6]
L = F + core + smp
json.dump(L, open(f'{ER}/chk_review_20261227.json', 'w'), ensure_ascii=False)
print('WF2', len(F), 'WT2 何回も・離れた', len(core), 'WT2 1 回だけ（見本）', len(smp), '計', len(L))
