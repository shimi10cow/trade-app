# 12/26 (user: 3波の中が悪いのは、3波の中の何波か・レンジに巻き込まれているかによるのでは): for every candidate, from the as-of snapshot,
# how many H4 起点 (both views) were made in the 30 days before the entry (many = the H4 count keeps restarting = range-like), and the
# own-view H4 wave size so far (from its 起点 to now, ATR4). Data only, no rule.
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
L = json.load(open(os.path.join(HERE, '..', 'results', 'cls_labels.json')))
for e in L:
    te = e['te']; now = te if pagetime.usdst(te) else te - 60
    S = vnow.snapshot(now); M = S['H4']
    e['h4org30'] = sum(1 for m in M if m['txt'] == '起点' and te - 30 * 1440 <= m['t'] <= te)
json.dump(L, open(os.path.join(HERE, '..', 'results', 'cls_labels.json'), 'w'), ensure_ascii=False)
