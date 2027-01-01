# 1/1 scan2: あなた「（H4 4 波の中だけ H1 4 波以上を外すのは）あんま綺麗じゃないな。水平線と TL と両方で見たい。TL は時間足ごとに分けてほしい」
#  → results/eu21c/scan2.md（読むだけ）。scan1 と同じ本線（H4 4・6 波、新しい数え、11 ペア、A2）と根拠（触れた後に届いた線も入れる）。
#  根拠の組み合わせ：水平線があるか × どの時間足の TL があるか（H1・H4・日足）。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/scan1.py').read().split("o = ['# 本線")[0]
exec(src)
def combo(e):
    tl = {g['k'].split()[-1] for g in e['_gx1'] if 'p1' in g}; hz = any('p1' not in g and 'p' in g for g in e['_gx1'])
    t = '・'.join(x for x in ('H1', 'H4', 'D1') if x in tl)
    if not t: return '水平線だけ' if hz else '線なし'
    return ('水平線 ＋ ' if hz else '') + 'TL ' + t.replace('D1', '日足')
for e in B: e['_c'] = combo(e)
def cell(g):
    if len(g) < 20: return f'{len(g)} 件'
    r = [e['_r'] for e in g]; return f'{np.mean(r):+.2f}（{len(g)}）'
def half(g):
    if len(g) < 20: return '—'
    a = [e['_r'] for e in g if e['yr'] <= 2014]; b = [e['_r'] for e in g if e['yr'] > 2014]; return f"{np.mean(a) if a else 0:+.2f}・{np.mean(b) if b else 0:+.2f}"
def lowp(v):
    lo = cnt = 0
    for p in PR:
        x = [e['_r'] for e in byp[p] if e['_c'] == v]; y = [e['_r'] for e in byp[p] if e['_c'] != v]
        if len(x) >= 5 and y: cnt += 1; lo += np.mean(x) < np.mean(y)
    return f'{lo}/{cnt}'
def pval(v):
    m = np.array([e['_c'] == v for e in B])
    if m.sum() < 20: return '—'
    d = RR[m].mean() - RR[~m].mean(); return f"{100*np.mean(np.abs(RN[m].mean(0) - RN[~m].mean(0)) >= abs(d)):.0f}%"
ORD = ['水平線だけ', 'TL H1', 'TL H4', 'TL 日足', 'TL H1・H4', 'TL H1・日足', 'TL H4・日足', 'TL H1・H4・日足', '水平線 ＋ TL H1', '水平線 ＋ TL H4', '水平線 ＋ TL 日足', '水平線 ＋ TL H1・H4', '水平線 ＋ TL H1・日足', '水平線 ＋ TL H4・日足', '水平線 ＋ TL H1・H4・日足', '線なし']
vals = [v for v in ORD if any(e['_c'] == v for e in B)] + sorted({e['_c'] for e in B} - set(ORD))
o = ['# 根拠の組み合わせ（水平線 × TL の時間足）：本線 H4 4・6 波、新しい数え、11 ペア、A2', '', f'本線：{len(B)} 件・1 件あたり {RR.mean():+.3f}R。各マス：1 件あたり R（件数）。20 件未満は件数だけ。たまたま＝ペアの中で R を混ぜて 300 回、その組と残りの差と同じくらい以上が出た割合。', '',
     '| 根拠 | 全部 | H4 4 波 | H4 6 波 | 前半・後半 | たまたま | 低いペア |', '|---|---|---|---|---|---|---|']
for v in vals:
    g = [e for e in B if e['_c'] == v]
    o.append(f"| {v} | {cell(g)} | {cell([e for e in g if nn(e, 'H4') == 4])} | {cell([e for e in g if nn(e, 'H4') == 6])} | {half(g)} | {pval(v)} | {lowp(v)} |")
o += ['', '## まとめ（TL の一番上の時間足で）', '', '| 根拠 | 全部 | H4 4 波 | H4 6 波 | 前半・後半 |', '|---|---|---|---|---|']
top = lambda e: next((x for x in ('日足', 'H4', 'H1') if x in e['_c']), None)
for hz in (False, True):
    for t in ('H1', 'H4', '日足', None):
        g = [e for e in B if ('水平線' in e['_c']) == hz and top(e) == t]
        if not g: continue
        lab = ('水平線 ＋ ' if hz else '') + (f'TL（一番上が {t}）' if t else '') if (hz or t) else '線なし'
        if hz and not t: lab = '水平線だけ'
        o.append(f"| {lab} | {cell(g)} | {cell([e for e in g if nn(e, 'H4') == 4])} | {cell([e for e in g if nn(e, 'H4') == 6])} | {half(g)} |")
open(f'{ER}/results/eu21c/scan2.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
