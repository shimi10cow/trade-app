"""1/2 あなた「終わったら 11 通貨の成績表を出して」: run22 の 11 銘柄。2R＝mfe 2 以上、スプ込み＝mfe ≥ 2 ＋ スプレッド ÷ R
（1/2 あなたの決め：EURUSD・GBPUSD・AUDUSD・USDJPY・EURJPY・AUDJPY 2 pips、USDCAD・GBPJPY・CADJPY 3 pips、GOLD 値段の 0.025%、BTCUSD 0.08%）。
取っておく年に入った入り（年をまたいだもの）は外す。読むだけ。"""
import json, collections, datetime
P = [('EURUSD', 'eu22', 2, (2008, 2015, 2020)), ('AUDUSD', 'au22', 2, (2011, 2017, 2023)), ('GBPUSD', 'gu22', 2, (2010, 2016, 2022)),
     ('USDCAD', 'uc22', 3, (2005, 2012, 2018)), ('USDJPY', 'uj22', 2, (2007, 2014, 2021)), ('EURJPY', 'ej22', 2, (2006, 2013, 2019)),
     ('GBPJPY', 'gj22', 3, (2005, 2012, 2018)), ('AUDJPY', 'aj22', 2, (2004, 2009, 2024)), ('CADJPY', 'cj22', 3, (2010, 2016, 2022)),
     ('GOLD', 'go22', 0.00025, (2009, 2016, 2022)), ('BTCUSD', 'bt22', 0.0008, (2020, 2024))]
yr = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC).year
def cost(s, c, e):
    if s in ('GOLD', 'BTCUSD'): return c * e['px']
    return c * (0.01 if s.endswith('JPY') else 0.0001)
ALL = []; out = ['# 11 通貨の成績（1/2）', '', '2R＝mfe 2 以上。スプ込み＝スプレッドの分だけ多く伸びた時だけ 2R（mfe ≥ 2 ＋ スプレッド ÷ 損切りの幅）。取っておく年に入った入りは外した。', '',
      '## 通貨ごと', '', '| 通貨 | スプレッド | 入り | 2R | スプ込み 2R | スプレッド ÷ 損切りの幅（真ん中） | 外した（取っておく年） |', '|---|---|---|---|---|---|---|']
def pct(L, k='ok'): return round(100 * sum(e[k] for e in L) / len(L)) if L else 0
for s, w, c, ho in P:
    A = json.load(open(f'results/{w}/all.json')); B = [e for e in A if yr(e['te']) not in ho]
    for e in B:
        e['_s'] = s; e['_c'] = cost(s, c, e) / e['R'] if e.get('R') else 0
        e['ok'] = e.get('mfe', 0) >= 2; e['okc'] = e.get('mfe', 0) >= 2 + e['_c']
    ALL += B; cs = sorted(e['_c'] for e in B)
    sp = f'{c} pips' if c >= 1 else f'{c * 100:g}%'
    out.append(f"| {s} | {sp} | {len(B)} | {pct(B)}% | {pct(B, 'okc')}% | {cs[len(cs) // 2]:.3f}R | {len(A) - len(B)} |")
cs = sorted(e['_c'] for e in ALL)
out.append(f"| **11 通貨** | | **{len(ALL)}** | **{pct(ALL)}%** | **{pct(ALL, 'okc')}%** | {cs[len(cs) // 2]:.3f}R | |")
def tab(title, g, rows=None):
    D = collections.defaultdict(list)
    for e in ALL:
        k = g(e)
        if k is not None: D[k].append(e)
    out.extend(['', f'## {title}', '', '| 分け | 入り | 2R | スプ込み 2R |', '|---|---|---|---|'])
    for k in (rows or sorted(D)):
        L = D.get(k, [])
        if L: out.append(f"| {k} | {len(L)} | {pct(L)}% | {pct(L, 'okc')}% |")
def gk(e):
    k = e.get('hk') or e.get('line') or ''
    return '水平線' if not k.startswith(('推進TL', '調整TL')) else k.replace('推進TL ', 'TL ').replace('調整TL ', 'TL ')
tab('根拠で分ける', gk, ['水平線', 'TL H1', 'TL H4', 'TL D1'])
for tf in ('d1', 'h4', 'h1'):
    tab(f'{tf.upper()} のダウの向き（入りと同じ／逆）', lambda e, tf=tf: None if not e.get(tf) else ('同じ' if e[tf] == e['v'] else '逆'), ['同じ', '逆'])
def tld(e):
    x = [t for t in (e.get('rx') or {}).get('tlx', []) if t.get('dow') is not None]
    return None if not x else ('同じ' if x[0]['dow'] > 0 else '逆')
tab('TL の根拠だけ：その TL の時間足のダウ（入りと同じ／逆）', tld, ['同じ', '逆'])
def h4n(e):
    o = ((e.get('lab') or {}).get('H4') or {}).get('own')
    return None if not o else (f"{o['ph']} {o['n']}波" if o['n'] < 8 else f"{o['ph']} 8波以上")
tab('H4 の波（入りの向きの数え）', h4n, [f'押し {n}波' for n in (2, 4, 6)] + ['押し 8波以上'] + [f'推進 {n}波' for n in (1, 3, 5, 7)] + ['推進 8波以上'])
def cb(e):
    c = e['_c']; return 'スプレッド 0.05R 未満' if c < 0.05 else ('0.05〜0.1R' if c < 0.1 else '0.1R 以上（損切りが狭い）')
tab('スプレッド ÷ 損切りの幅', cb, ['スプレッド 0.05R 未満', '0.05〜0.1R', '0.1R 以上（損切りが狭い）'])
open('results/rep11_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
