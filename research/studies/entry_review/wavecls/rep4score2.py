"""1/2 あなた「調整 TL の 1 点は H1 ではなく、転換の TL（H4・日足の転換確認の調整 TL）で。ダウ転換する前の線、転換した後でも言うが、1 個前の線がもう抜けているか」:
転換確認の調整 TL（1/1 の決め・ctsel.py と同じ）：入りと逆に傾く線（買いなら下がる線、ページの自動の線 ptl_/ctl_）で、1 点目がその時間足の入りの向きの数えの起点より前、
割れたのが起点から入りまで。H4 か日足のどちらかが割れていれば 1 点。残りは rep4score.py と同じ（推進 TL 日足・H4 ＋2、水平線 ＋1、MA ＋1）。読むだけ。"""
import json, runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4score.py')
B, r, yr, n, ev, parts, cell, BOX = G['B'], G['r'], G['yr'], G['n'], G['ev'], G['parts'], G['cell'], G['BOX']
SP = '/tmp/claude-0/s/784052288241/scratchpad/review/data'; LN = {}
for s in {e['_s'] for e in B}:
    P = json.load(open(f'{SP}/ptl_{s}.json')); Q = json.load(open(f'{SP}/ctl_{s}.json')); LN[s] = {tf: P.get(tf, []) + Q.get(tf, []) for tf in ('H4', 'D1')}
def tc(e, tf):
    o = ((e['lab'].get(tf) or {}).get('own') or {}).get('org')
    if not o: return None
    v, te = e['v'], e['te']
    return any(v * (x[5] - x[3]) < 0 and x[2] < o and x[7] and o <= x[7] <= te for x in LN[e['_s']][tf])
CT = {id(e): (tc(e, 'H4'), tc(e, 'D1')) for e in B}
ct1 = lambda e: 1 if any(CT[id(e)]) else 0
p2 = lambda e: parts(e)[:3] + (ct1(e),)
sc = lambda e: sum(p2(e))
out = ['# 土台：裁量の点数（調整 TL＝H4・日足の転換確認の調整 TL、11 通貨、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。点数＝推進 TL（日足・H4）2＋水平線 1＋MA 1＋転換確認の調整 TL 割れ（H4 か日足）1。', '',
       '## 転換確認の調整 TL だけ', '', '| 分け | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
for t, f in (('H4 が割れた', lambda e: CT[id(e)][0]), ('H4 が割れていない（線なし含む）', lambda e: CT[id(e)][0] is False), ('日足が割れた', lambda e: CT[id(e)][1]), ('日足が割れていない（線なし含む）', lambda e: CT[id(e)][1] is False),
             ('H4 か日足が割れた（1 点）', lambda e: ct1(e) == 1), ('どちらも割れていない', lambda e: ct1(e) == 0), ('H4 も日足も割れた', lambda e: CT[id(e)][0] and CT[id(e)][1])):
    out.append(f'| {t} | ' + ' | '.join(cell([e for e in B if bf(e) and f(e)]) for _, bf in BOX) + ' |')
for title, fn in (('点数ごと', lambda e, p: sc(e) == p), ('この点数以上', lambda e, p: sc(e) >= p)):
    out += ['', f'## {title}', '', '| 点数 | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
    for p in range(0, 6):
        L = [e for e in B if fn(e, p)]
        if L: out.append(f"| {p} 点{'以上' if '以上' in title else ''} | " + ' | '.join(cell([e for e in L if bf(e)]) for _, bf in BOX) + ' |')
out += ['', '## 組み合わせごと', '', '| 推進 TL | 水平線 | MA | 転換確認の調整 TL | 点数 | 全体 |', '|---|---|---|---|---|---|']
C = collections.defaultdict(list)
for e in B: C[p2(e)].append(e)
for k in sorted(C, key=lambda k: (-sum(k), k)):
    out.append(f"| {'○' if k[0] else '−'} | {'○' if k[1] else '−'} | {'○' if k[2] else '−'} | {'○' if k[3] else '−'} | {sum(k)} | {cell(C[k])} |")
open('results/rep4score2_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
