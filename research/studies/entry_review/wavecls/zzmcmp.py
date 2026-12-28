# 12/28 (user: 「0.5ATR4、1.9ATR、この差を見たい。成績どう変わるのかも見たい。単に 1 対 1 の比較じゃなくて、エリアだったり形ごととか、細かく分類した上での比較」):
#  new M15 trigger (TRIGN=1 REARM=1) on 4 years (2010・2013・2017・2023), highs/lows by 0.5 x ATR4 zigzag (scratchpad trign/) vs the chart's Dow points 1.9 x M15 ATR7 (trign_m/, ZZM=1.9).
#  Same flags otherwise. → results/zzm_trign_4y.md
import json, collections, statistics as st
SP = '/tmp/claude-0/s/784052288241/scratchpad'; YS = (2010, 2013, 2017, 2023)
A = {y: json.load(open(f'{SP}/trign/wide_{y}.json')) for y in YS}; B = {y: json.load(open(f'{SP}/trign_m/wide_{y}.json')) for y in YS}
AA = [e for y in YS for e in A[y]]; BB = [e for y in YS for e in B[y]]
r2 = lambda g: f"{round(100 * sum(e['mfe'] >= 2 for e in g) / len(g))}%（{len(g)}）" if g else '—'
sl = lambda g: f"{st.median(e['Ra4'] for e in g):.2f}" if g else '—'
kind = lambda e: 'ダブルボトム・トップ' if 'ダブル' in e['trig'] else 'ダウ転換'
L = ['# M15 の高値・安値の数え方：0.5 ATR4 と 1.9 ATR7（チャートのダウの点）の比べ（新しい決まり、4 年）', '',
     '2R の後のかっこは件数。損切り幅は中央、ATR4。', '']
def tab(title, keyf, keys=None):
    ga, gb = collections.defaultdict(list), collections.defaultdict(list)
    for e in AA:
        for k in keyf(e): ga[k].append(e)
    for e in BB:
        for k in keyf(e): gb[k].append(e)
    ks = keys or sorted(set(ga) | set(gb), key=lambda k: -len(ga[k]) - len(gb[k]))
    L.extend([f'## {title}', '', '| | 0.5 ATR4：2R | 1.9 ATR7：2R | 0.5 損切り | 1.9 損切り |', '|---|---|---|---|---|'])
    for k in ks: L.append(f'| {k} | {r2(ga[k])} | {r2(gb[k])} | {sl(ga[k])} | {sl(gb[k])} |')
    L.append('')
tab('全体', lambda e: ['全部'])
tab('年', lambda e: [str(__import__('datetime').datetime.utcfromtimestamp(e['te'] * 60).year)])
tab('形（入り方）', lambda e: [kind(e)])
tab('根拠（エリア）：入りに含まれる根拠ごと（1 つの入りが複数に入る）', lambda e: e['line'].split('・'))
tab('根拠が 1 つか 2 つ以上か', lambda e: ['根拠 1 つ' if '・' not in e['line'] else '根拠 2 つ以上'])
tab('売り買い', lambda e: ['買い' if e['v'] > 0 else '売り'])
tab('根拠 × 形', lambda e: [f"{g}・{kind(e)}" for g in e['line'].split('・')])
# same touch: entry changed or not
ta = {(e['v'], e['t0']): e for e in AA}; tb = {(e['v'], e['t0']): e for e in BB}
both = [k for k in ta if k in tb]; same = [k for k in both if ta[k]['te'] == tb[k]['te']]; diff = [k for k in both if ta[k]['te'] != tb[k]['te']]
early = [k for k in diff if tb[k]['te'] < ta[k]['te']]; late = [k for k in diff if tb[k]['te'] > ta[k]['te']]
L.extend(['## 同じ触れで比べる', '', '| | 件数 | 0.5 ATR4：2R | 1.9 ATR7：2R | 時間差の中央（時間） |', '|---|---|---|---|---|',
          f"| 同じ足で入った | {len(same)} | {r2([ta[k] for k in same])} | {r2([tb[k] for k in same])} | 0 |",
          f"| 1.9 の方が早い | {len(early)} | {r2([ta[k] for k in early])} | {r2([tb[k] for k in early])} | {st.median((ta[k]['te'] - tb[k]['te']) / 60 for k in early) if early else 0:.1f} |",
          f"| 1.9 の方が遅い | {len(late)} | {r2([ta[k] for k in late])} | {r2([tb[k] for k in late])} | {st.median((tb[k]['te'] - ta[k]['te']) / 60 for k in late) if late else 0:.1f} |",
          f"| 0.5 だけで入った（1.9 では同じ触れで入らない） | {len([k for k in ta if k not in tb])} | {r2([ta[k] for k in ta if k not in tb])} | — | |",
          f"| 1.9 だけで入った（0.5 では同じ触れで入らない） | {len([k for k in tb if k not in ta])} | — | {r2([tb[k] for k in tb if k not in ta])} | |", ''])
open('results/zzm_trign_4y.md', 'w').write('\n'.join(L)); print('\n'.join(L))
json.dump(dict(same=same, early=early, late=late, aonly=[k for k in ta if k not in tb], bonly=[k for k in tb if k not in ta]), open(f'{SP}/zzm_keys.json', 'w'))
