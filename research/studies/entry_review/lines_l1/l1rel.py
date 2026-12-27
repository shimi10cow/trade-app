"""12/27 走り倍率 (user: 「走り倍率は結構よかった感触。データとして確定できないか」).
WM1・WA1 answers: 走り倍率 above 3 → mostly 「使わない（トレンドが走った後）」, except a line that price came back to and bounced off on the way
(1時間 06-11-02: 「10月31の17時にも反発してるから使う」; 1時間 04-11-02: 「10/28、10/30 で効いてる」; 4H 13-05-29: 「5/24 で効いてる」).
  rel   = 走り倍率 (l1feat)
  react = touches of the line after the peak of the run (the best price after the 2nd point) and at least 4 bars before this touch
         = 「走った後に一度戻ってきて効いた」
Labels: every answered item (WF1・WT1・WF2・WT2・WM1・WA1) whose answer is about using the line. 20 years: lines_l1/touch_feat.json."""
import json, sys, numpy as np, pandas as pd
sys.argv = ['x']; exec(open('/home/user/trade-app/research/studies/entry_review/lines_l1/l1feat.py').read().split("if __name__")[0])
def react(tf, v, ln, t):
    J, h, l, A, bar = B[tf]; ta, pa, tb, pb = ln; a, b, k = J.searchsorted(ta), J.searchsorted(tb), J.searchsorted(t, 'right') - 1
    if k <= b + 1: return 0
    hi = h if v > 0 else -l; y = l if v > 0 else -h; sl = (pb - pa) / max(1, b - a)
    pk = b + int(np.argmax(hi[b:k])); n = 0; last = -9
    for j in range(pk + 1, k - 3):
        if abs(y[j] - v * (pa + sl * (j - a))) <= 0.25 * A[j] and j - last > 3: n += 1; last = j
    return n
if __name__ == '__main__':
    ER = '/home/user/trade-app/research/studies/entry_review'
    D = {}
    for l_ in open(f'{ER}/db/whynot_20261227f.jsonl'):
        try: y_ = json.loads(l_); D[y_['id']] = ((y_['data'].get('ans') or '') + ' ' + (y_['data'].get('note') or '')).strip()
        except Exception: pass
    IT = {}
    for f in ('chk_wf1.json', 'chk_wt1.json', 'chk_review_20261227.json', 'chk_l2_20261227.json'):
        for x in json.load(open(f'{ER}/results/{f}')): IT[x['id']] = x
    old = {r['id']: r['lab'] for r in json.load(open(f'{ER}/lines_l1/answers_feat.json'))}
    NEW = {'WA1-D1-2006-07-19': 'OK', 'WA1-H1-2006-11-02': 'OK', 'WA1-H1-2009-11-11': 'NG', 'WA1-H1-2014-04-17': 'NG', 'WA1-H1-2021-09-11': 'NG',
           'WA1-H4-2010-10-12': 'OK', 'WA1-H4-2010-10-13': 'OK', 'WA1-H4-2019-03-14': 'NG', 'WA1-H4-2022-07-20': 'NG', 'WA1-H4-2022-07-25': 'NG',
           'WA1-H4-2025-05-02': 'NG', 'WF2-H1-2004-11-02': 'OK', 'WF2-H1-2005-09-22': 'OK', 'WF2-H1-2017-02-09': 'OK', 'WF2-H1-2017-09-13': 'NG',
           'WF2-H1-2019-11-14': 'OK', 'WF2-H4-2012-01-03': 'OK', 'WM1-H1-2006-06-15': 'NG', 'WM1-H1-2014-02-18': 'OK', 'WM1-H1-2014-07-21': 'NG',
           'WM1-H1-2019-10-08': 'NG', 'WM1-H4-2007-07-27': 'NG', 'WM1-H4-2007-08-03': 'NG', 'WM1-H4-2009-01-15': 'NG', 'WM1-H4-2013-02-15': 'NG',
           'WT2-H1-2003-11-05': 'OK'}   # 「微妙」(WM1 1時間 12-12-20, WF2 4H 13-05-29) left out; 4H 25-05-02 「いらないっちゃいらない」 = NG
    lab = {**{k: v for k, v in old.items() if v in ('OK', 'NG')}, **NEW}
    rows = []
    for k_, x in IT.items():
        s = k_[7:24]
        if s not in lab: continue
        ln = x['lns'][0]; tf = ln['tf'] if ln.get('tf') in B else x['ln']['tf']
        st = [z for z in x['lns'][1:] if '急な線' in z.get('lab', '')]
        L4 = (ln['ta'], ln['pa'], ln['tb'], ln['pb'])
        f_ = feat(tf, x['s'], L4, x['t'], (st[0]['ta'], st[0]['pa'], st[0]['tb'], st[0]['pb']) if st else None)
        if f_ and not any(r['id'] == s for r in rows): rows.append(dict(id=s, lab=lab[s], tf=tf, react=react(tf, x['s'], L4, x['t']), **f_))
    json.dump(rows, open(f'{ER}/lines_l1/answers_rel.json', 'w'), ensure_ascii=False, default=float)
    ok = [r for r in rows if r['lab'] == 'OK']; ng = [r for r in rows if r['lab'] == 'NG']
    print('答えた件', len(ok), 'OK', len(ng), 'NG')
    for th in (2, 2.5, 3, 3.5):
        for nm, f in (('走り倍率だけ', lambda r: r['rel'] > th), ('走り倍率 かつ 走った後に効いていない', lambda r: r['rel'] > th and r['react'] == 0)):
            print(f'{nm} > {th}: NG {sum(map(f, ng))}/{len(ng)} 捕まえる・OK {sum(map(f, ok))}/{len(ok)} 落ちる')
    print('--- 走り倍率 2.5 より上の件')
    for r in sorted([r for r in rows if r['rel'] > 2.5], key=lambda r: r['rel']): print(r['lab'], r['id'], r['tf'], '倍率', r['rel'], '古さ', r['age'], '走った後に効いた', r['react'])
    # 20 years
    T = json.load(open(f'{ER}/lines_l1/touch_feat.json'))
    for w in T: w['react'] = react(w['tf'], w['v'], (w['ta'], w['pa'], w['tb'], w['pb']), w['t0'])
    json.dump(T, open(f'{ER}/lines_l1/touch_feat.json', 'w'), ensure_ascii=False, default=float)
    yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year
    def r2(Y):
        if not Y: return '0'
        E = [e for e in Y if yr(e['te']) % 2 == 0]; O = [e for e in Y if yr(e['te']) % 2 == 1]; g = lambda Z: f"{sum(e['mfe'] >= 2 for e in Z) / len(Z):.0%}" if Z else '-'
        return f"{len(Y)} 触れ 2R {g(Y)}（偶 {g(E)}・奇 {g(O)}）"
    print('--- 20 年'); print('全部', r2(T))
    for th in (2.5, 3):
        print(f'倍率 {th} より上・走った後に効いていない', r2([w for w in T if w['rel'] > th and w['react'] == 0]))
        print(f'倍率 {th} より上・走った後に効いた', r2([w for w in T if w['rel'] > th and w['react'] > 0]))
        print(f'倍率 {th} まで', r2([w for w in T if w['rel'] <= th]))
