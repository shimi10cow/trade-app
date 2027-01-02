"""1/2 あなた「（12 項目のうち記録で見られる）7・9・2・3・11・4・14 をやって」: 今の条件（決めた切り＋CTMUST＋H4P10CUT、H4 押し 2・4・6・8 波、4,693 件）で 1 つずつ。
それぞれ「当たる入り」と「当たる入りを切った後」。根拠・hzr は同じ足・同じ向きの重なりを合わせる。スプ込み 2R。読むだけ。
7  ぎりぎりで越えた水平線：hzr.bx（H4 の終値で水平線を越えた幅、ATR4）＜ 0.2。
9  調整 TL を ATR の 10 倍以上越えた入り：l3.x ≥ 10（だいぶ前の線を見ている）。
2  ダブルボトム（トップ）で M15 の調整 TL を大きく越えてから入った：trig にダブル かつ rx.m15.ct.Rx ≥ 1.5。
3  推進 TL をブレイクしすぎ：rx.tlx の Rx（推進 TL から入りの向きに何 R 先で入ったか、一番近いもの）≥ x。
11 H1 の 3 波の後（H1 4 波以上）の入りで、調整 TL の割れを確かめにしないと、CTMUST（A・B）で切られる入り。
4  TL が根拠（水平線なし）で、きっかけがただの M15 の高値更新（安値更新）だけ（trig＝M15 ダウ転換、TL の話なし）。
14 HTLCUT の幅を 2R → 3R（2〜3R 先に逆向きの上位足の線がある入りを足して切る）。"""
import runpy, io, contextlib, os, sys, collections
sys.path.insert(0, 'wavecls'); os.environ['HTLCUT'] = '1'
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4h8.py')
import htlcut, ctmust
K3, h4n, c, WS = G['K3'], G['h4n'], G['c'], G['WS']
Q = G['G']['G']; dn, n = Q['dn'], Q['n']; A = G['G']['A']
L = [e for e in K3 if h4n(e) in WS]
U = collections.defaultdict(set); HZ = {}
for e in A['ALL']:
    U[(e['_s'], e['te'], e['v'])].update(e['kinds'])
    if e.get('hzr') and e['hzr'].get('found'): HZ.setdefault((e['_s'], e['te'], e['v']), e['hzr'])
ks = lambda e: U[(e['_s'], e['te'], e['v'])]
MA = A['MA']; sl = lambda e: ((MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}).get('sl') if (MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}).get('sl') is not None else -1) >= 0
l3 = lambda e: e.get('l3') or {}
ct = lambda e: ((e.get('rx') or {}).get('m15') or {}).get('ct') or {}
tl = lambda e: min([y['Rx'] for y in (e.get('rx') or {}).get('tlx') or [] if y.get('Rx') is not None], default=None)
bx = lambda e: (HZ.get((e['_s'], e['te'], e['v'])) or {}).get('bx')
H3 = {'砦', '前の高値', '出入口'}; HZK = H3 | {'2回止まった', 'ダブルボトムのネック'}
def d3(e):
    ds = [d for d in (htlcut.dist(e, 'D1'), htlcut.dist(e, 'H4')) if d is not None]; return min(ds) if ds else None
ROWS = [
 ('7', '水平線を H4 の終値でぎりぎり越えた（0.2 ATR 未満）', lambda e: bx(e) is not None and bx(e) < 0.2),
 ('7', '参考：越え幅の記録がある入り全部', lambda e: bx(e) is not None),
 ('9', '調整 TL を ATR の 10 倍以上越えた', lambda e: (l3(e).get('x') or 0) >= 10),
 ('9', '参考：5〜10 倍', lambda e: 5 <= (l3(e).get('x') or 0) < 10),
 ('2', 'ダブルで、M15 の調整 TL から 1.5R 以上先で入った', lambda e: 'ダブル' in e['trig'] and (ct(e).get('Rx') or 0) >= 1.5),
 ('2', '参考：ダブルで 1〜1.5R', lambda e: 'ダブル' in e['trig'] and 1 <= (ct(e).get('Rx') or 0) < 1.5),
 ('3', '推進 TL から 2R 以上先で入った', lambda e: tl(e) is not None and tl(e) >= 2),
 ('3', '推進 TL から 3R 以上先で入った', lambda e: tl(e) is not None and tl(e) >= 3),
 ('11', 'H1 4 波以上で、調整 TL の割れを確かめにしないと切られる', lambda e: (n(e) or 0) >= 4 and l3(e).get('brok') and (bool(ks(e) & H3) or not sl(e))),
 ('11', '参考：H1 4 波以上で調整 TL が割れた入り全部', lambda e: (n(e) or 0) >= 4 and l3(e).get('brok')),
 ('4', 'TL だけが根拠で、きっかけがただの M15 の高値（安値）更新', lambda e: not (ks(e) & HZK) and e['trig'] == 'M15 ダウ転換'),
 ('4', '参考：水平線が根拠で、ただの高値（安値）更新', lambda e: bool(ks(e) & HZK) and e['trig'] == 'M15 ダウ転換'),
 ('14', '2〜3R 先に逆向きの上位足の線がある（3R にすると増えて切られる）', lambda e: (d3(e) is not None) and 2 <= d3(e) < 3),
]
out = ['# 12 項目のうち 7 つ（今の条件の後、11 通貨、1/2）', '', f'今の条件：H4 押し 2・4・6・8 波 {len(L)} 件 {c(L)}。セル＝スプ込み 2R（件数）前半/後半。', '',
       '| # | 当たる入り | H4 押し 2 波 | 4 波 | 6 波 | 8 波 | まとめ | 切った後 | 切った後：日足 3 波 |', '|---|---|---|---|---|---|---|---|---|']
for k, t, f in ROWS:
    out.append(f'| {k} | {t} | ' + ' | '.join(c([e for e in L if h4n(e) == w and f(e)]) for w in WS) + f" | {c([e for e in L if f(e)])} | {'—' if t.startswith('参考') else c([e for e in L if not f(e)])} | {'—' if t.startswith('参考') else c([e for e in L if not f(e) and dn(e) == 3])} |")
open('results/rep4re7_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
