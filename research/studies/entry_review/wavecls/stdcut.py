# 12/27 standard (user: 「両方標準にしてください」): after a wide run and labelwide.py, drop entries whose 1時間 own view is n >= 7
#  (7 波の中から先). Writes results/<WNAME>/wide_std.json and labels_std.json. The wave counts are as known at the entry (waves/vnow.py).
import json, os
W = os.environ.get('WNAME', 'wide_tlc'); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', W)
L = json.load(open(f'{D}/labels.json')); E = json.load(open(f'{D}/wide.json'))
cut = {(x['te'], x['v']) for x in L if x['lab']['H1']['own'] and x['lab']['H1']['own']['n'] >= 7}
# 12/28 (user: 「3×なし、消そう」): also the 1時間 3×なし cell = own view n in (2, 3) and no opposite view count
cut |= {(x['te'], x['v']) for x in L if x['lab']['H1']['own'] and x['lab']['H1']['own']['n'] in (2, 3) and not x['lab']['H1']['opp']}
json.dump([e for e in E if (e['te'], e['v']) not in cut], open(f'{D}/wide_std.json', 'w'), ensure_ascii=False)
json.dump([x for x in L if (x['te'], x['v']) not in cut], open(f'{D}/labels_std.json', 'w'), ensure_ascii=False)
print(W, 'cut', len(cut), 'left', len(E) - len(cut))
