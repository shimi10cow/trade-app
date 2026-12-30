# 12/30 review9c: あなた「ここからは切るべき条件を探した方が良いと思う」→ results/gj21/review9c.md（読むだけ）
#  ◎の中で、弱そうな所を 1 つずつ外した時：外れる件数・外れる所の 2R・残りの 2R・合計 R（2R 利確・届かなければ −1R の目安）の増減。
#  切って良い所＝外れる所の 2R が 33% 未満（2R 利確なら 1/3 を下回ると負け）。たまたまでないかは ① 9 通貨のうち何通貨で◎より下か ② 前半（2004〜2014）と後半（2015〜2026）の両方で下か、で見る。
import json, math
ER = '/home/user/trade-app/research/studies/entry_review'
_s = open(f'{ER}/wavecls/review9b.py').read().split("o = ['# ◎の中の根拠を分ける")[0]; exec(_s)
d75v = lambda e: e['hs'].get('d75'); ldxv = lambda e: e.get('ldx')
trig = lambda e: e.get('trig') or ''
CUTS = [('クロス前（20 と 75 のクロス前）', lambda e: pb(e) == 'クロス前'),
        ('押し 1 回目', lambda e: pb(e) == '押し 1 回目'),
        ('クロス前か押し 1 回目', lambda e: pb(e) in ('クロス前', '押し 1 回目')),
        ('75 から 0.5ATR 未満', lambda e: d75v(e) is not None and d75v(e) < 0.5),
        ('H1 の MA の間', lambda e: mapos(e) == '間'),
        ('M15 TL 抜けなしのダブル（いきなりダブル）', lambda e: trig(e) in ('M15 ダブルトップ', 'M15 ダブルボトム')),
        ('M15 TL 未抜け→ダウ転換', lambda e: trig(e) == 'M15 TL未抜け→ダウ転換'),
        ('M15 TL を抜けていない入り全部', lambda e: 'TL抜け' not in trig(e)),
        ('段階：伸び切り', lambda e: e.get('stage') == '伸び切り'),
        ('水平線「砦」', lambda e: '砦' in K(e)),
        ('推進TL H4 が根拠', lambda e: '推進TL H4' in K(e)),
        ('H1 の数えなし', lambda e: not own(e, 'H1')),
        ('H1 逆 1波（推進）', lambda e: opn(e, 'H1') == '逆 1波（推進）'),
        ('線から 1ATR 未満', lambda e: ldxv(e) is not None and ldxv(e) < 1),
        ('H4 の逆の数えなし', lambda e: not lab(e, 'H4', 'opp').get('n'))]
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
def half(e): return '前半' if e['yr'] <= 2014 else '後半'
o = ['# ◎の中で切る条件を探す（9 通貨、2 段目の後 keep2a）', '',
     '目安の R：2R に届いたら +2R、届かなければ −1R。**外れる所の 2R が 33% 未満なら、切ると合計 R が増える**（2R 利確は 3 回に 1 回勝てば ±0）。', '']
M = {nm: [e for e in E if MARU(e)] for nm, E in P3}; AM = [e for g in M.values() for e in g]
o += [f"◎全体：{len(AM)} 件・2R {100*r2(AM):.0f}%・合計 {tr(AM):+d}R（1 件あたり {tr(AM)/len(AM):+.2f}R）。前半 {100*r2([e for e in AM if half(e)=='前半']):.0f}%・後半 {100*r2([e for e in AM if half(e)=='後半']):.0f}%。", '',
      '| 切る条件 | 外れる件数 | 外れる所の 2R | 残りの 2R | 合計 R の増減 | 残り 1 件あたり R | ◎より下だった通貨 | 前半・後半の外れる所の 2R | 判定 |', '|---|---|---|---|---|---|---|---|---|']
for nm, f in CUTS:
    out = [e for e in AM if f(e)]; keep = [e for e in AM if not f(e)]
    if not out: continue
    dn = 0; cnt = 0
    for _, g in M.items():
        x = [e for e in g if f(e)]
        if len(x) >= 5: cnt += 1; dn += r2(x) < r2(g)
    hs = [[e for e in out if half(e) == h] for h in ('前半', '後半')]
    hr = '・'.join(f"{100*r2(h):.0f}%（{len(h)}）" if h else '—' for h in hs)
    good = r2(out) < 1/3 and all(h and r2(h) < r2(AM) for h in hs) and dn >= cnt * 2 / 3
    o.append(f"| {nm} | {len(out)} | {100*r2(out):.0f}% | {100*r2(keep):.0f}% | {tr(keep)-tr(AM):+d}R | {tr(keep)/len(keep):+.2f}R | {dn}/{cnt} | {hr} | {'**候補**' if good else ''} |")
o += ['', '「◎より下だった通貨」＝外れる所が 5 件以上ある通貨のうち、その通貨の◎全体より 2R の率が低かった数。', '「候補」＝外れる所の 2R が 33% 未満、前半・後半とも◎全体より低い、3 分の 2 以上の通貨で◎より低い、の 3 つを全部満たす。', '']
# 候補を重ねた時
C = [(nm, f) for nm, f in CUTS if nm in ('クロス前か押し 1 回目', 'M15 TL 抜けなしのダブル（いきなりダブル）', '段階：伸び切り', '75 から 0.5ATR 未満')]
o += ['## 重ねて切った時（上の表で弱かったものを順に足す）', '', '| 切ったもの | 残りの件数 | 残りの 2R | 3R | 合計 R | 1 件あたり R | 1 通貨 1 年あたりの入り |', '|---|---|---|---|---|---|---|']
cur = AM; nm_s = []
for nm, f in C:
    cur = [e for e in cur if not f(e)]; nm_s.append(nm)
    o.append(f"| ＋{nm} | {len(cur)} | {100*r2(cur):.0f}% | {100*rr(cur,3):.0f}% | {tr(cur):+d}R | {tr(cur)/len(cur):+.2f}R | {len(cur)/9/20:.1f} 回 |")
o += ['', '注意：重ねるほど、たまたまに合わせてしまう心配が増える（切る条件は、この表を見て選んでいる）。最後は取っておいた年で確かめる。', '']
open(f'{ER}/results/gj21/review9c.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
