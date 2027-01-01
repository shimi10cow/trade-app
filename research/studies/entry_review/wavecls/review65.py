# 1/1 review65: あなた「3 に進む」（③ 線の足がもう転換してきている時、最初にできた角度のない線は使わない）→ results/eu21c/review65.md（読むだけ）。
#  sp_backup/top/tlfam6.py で、根拠の H1 TL に 12/27 の「立場」と「転換の段階」を付けた（results/<dir>/tlfam6.json）。枝・カット 1・2 の後・A2。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review62.py').read().split("o = ['# H1 の TL：")[0]
exec(src)
DR = dict(ユーロドル='eu21c', AUDJPY='aj21', GBPJPY='gj21', CADJPY='cj21', EURJPY='ej21', USDCHF='uf21')
TF = {s: json.load(open(f'{ER}/results/{d}/tlfam6.json')) for s, d in DR.items()}
M = [e for e in L2 if e['_s'] in NOW6 and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
F = lambda e: TF[e['_s']].get(f"{e['te']},{e['v']}") or []
def row(t, g):
    s = st(g); return f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else f"| {t} | {len(g)} | — | — | — | — | — |"
P = ['1本だけ', '一番新しい', '緩い方・急な線は割れた', '緩い方・急な線は生きている']; S = ['A 転換なし', 'B 下の足だけ転換', 'C 線の足で1波', 'D 1・2・3波', 'E それ以上']
X = [e for e in M if F(e)]
o = ['# ③ 根拠の H1 TL の立場と転換の段階（今の 6 通貨、枝、カット 1・2 の後、A2）', '',
     '立場：1本だけ／一番新しい（前の線も生きている）／緩い方・急な線は割れた（後から引いた、もっと急な同じ向きの H1 の線が、入りの前に割れた）／緩い方・急な線は生きている。',
     '段階：線の 2 点目（緩い方は急な線の 2 点目）の後に始まった逆の動き。A 転換なし／B M15 だけ転換／C H1 で逆の 1 波／D H1 で逆の 1・2・3 波／E それ以上。', '',
     f'枝 {len(M)} 件のうち、根拠に H1 TL がある入り {len(X)} 件（線が 2 本以上ある入りは、それぞれの行に入る）。', '', '| 立場 | 段階 | 件数 | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|---|']
for p in P:
    for s in S:
        g = [e for e in X if any(l['pos'] == p and l['stage'] == s for l in F(e))]
        if g: o.append(row(f'{p} | {s}', g))
def gone(e, bad):
    L = F(e); return bool(L) and all(bad(l) for l in L) and len(L) == len(e['_gx1'])
o += ['', '## 外す案（外した線しか根拠がない入りは消える）', '', '| 外す H1 TL | 消える入り | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|']
C = [('緩い方・急な線は割れた（段階を問わず）', lambda l: l['pos'] == '緩い方・急な線は割れた'),
     ('緩い方・急な線は割れた × H1 で転換（C・D・E）', lambda l: l['pos'] == '緩い方・急な線は割れた' and l['stage'][0] in 'CDE'),
     ('どの立場でも H1 で転換（C・D・E）', lambda l: l['stage'][0] in 'CDE'),
     ('緩い方（急な線が割れた・生きている）', lambda l: l['pos'].startswith('緩い方'))]
for t, b in C: o.append(row(t, [e for e in M if gone(e, b)]))
o += ['', '| 残った入り | 件数 | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|', row('今（外さない）', M)]
for t, b in C: o.append(row(t + 'を外す', [e for e in M if not gone(e, b)]))
ex = [e for e in M if e['_s'] == 'ユーロドル' and pd.Timestamp(int(e['t0']) * 60, unit='s').strftime('%Y-%m-%d') == '2025-10-29']
o += ['', '参考：あなたが挙げた EURUSD 2025-10-29 買い → ' + '・'.join(f"{l['pos']}・{l['stage']}" for e in ex for l in F(e))]
open(f'{ER}/results/eu21c/review65.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
