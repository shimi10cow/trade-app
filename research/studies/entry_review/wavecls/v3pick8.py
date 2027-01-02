"""1/2 V3（7 回目のチャート 20 件）。あなた「合わなかったものを全部出して、俺の判定もずれているかもしれない。本当に悪いものだけ削りたい、削りすぎたくない。気になるものも入れて 20 件」。
急落：押しの始まり（線に向かってきた H1 のトレンドの始まり）から触れた時までの中で、4 時間で 2 ATR4 以上（v3sel8）。
今の決め方：急落の安値から入りの底までに 1 ATR4 以上戻した・急落の後に M15 の転換あり・急落の後に H1 の山 のどれかで残す、他は切る。
合わなかった 15 件（今までの答えと比べて）＋ 新しい微妙なもの 5 件（戻した幅 0.8〜1.2）。"""
import runpy, json, os, shutil, pickle, glob
import pandas as pd
G = runpy.run_path('wavecls/c4693.py'); L, ks, h4n, dn, n = G['L'], G['ks'], G['h4n'], G['dn'], G['n']; ts = lambda t: pd.Timestamp(int(t) * 60, unit='s')
O = pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3i.pkl', 'rb'))
key = lambda e: (e['_s'], e['te'], e['v']); E = {key(e): e for e in L}
A = {}
for f in ['db/v12345_ans2_20270102.json', 'db/v3rd_ans_20270102.json', 'db/v3_4_ans_20270102.json', 'db/v3_5_ans_20270102.json', 'db/v3_6_ans_20270102.json']: A.update(json.load(open(f)))
shown = set(); MIS = []
for f in sorted(glob.glob('results/sel_dm_20270102*.json')):
    for s, S in json.load(open(f)).items():
        for k, it in S.items():
            te, v = map(int, k.split(',')); shown.add((s, te, v))
            if it.get('item') != 'V3' or (s, te, v) not in E or any(x[0] == (s, te, v) for x in MIS): continue
            e = E[(s, te, v)]; nt = A.get(f"{s}-DWV3-{ts(e['t0']).strftime('%Y-%m-%d-%H%M')}", {}).get('note', '')
            if not nt or '迷う' in nt: continue
            if '消したい' in nt or 'エンリーしたくない' in nt: ans = '切る'
            elif any(w in nt for w in ('残す', 'OK', 'Ok', '切らない', 'ありから', 'いいか')): ans = '残す'
            else: continue
            o = O.get((s, te, v)); r = '切る' if o and o['cut'] else '残す'
            if r != ans: MIS.append(((s, te, v), ans, nt))
print('合わなかった', len(MIS))
new = sorted([k for k, o in O.items() if k not in shown and k in E and 0.8 <= o['up'] <= 1.2], key=lambda k: k[1])
NEW = [new[round(i * (len(new) - 1) / 4)] for i in range(5)]
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_v3_7.json'): shutil.copy(p, 'results/sel_dm_20270102_before_v3_7.json')
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']; o2 = {s: {} for s in PG}
for k, ans, nt in MIS + [(k, None, '') for k in NEW]:
    e = E[k]; o = O.get(k); v = e['v']; xl = []
    if o:
        xl = [dict(k='hz', lab='押しの始まり', tf='H1', ta=o['st'], pa=o['stp'], tb=e['te'], pb=o['stp'], t0=o['st'], br=0),
              dict(k='hz', lab='急落の安値' if v > 0 else '急騰の高値', tf='H1', ta=o['clt'], pa=o['clp'], tb=e['te'], pb=o['clp'], t0=o['clt'], br=0)]
        if o['tk']: xl.append(dict(k='hz', lab=f"戻した所（{o['up']:.1f} ATR4）", tf='M15', ta=o['tk'] - 120, pa=o['pk'], tb=o['tk'] + 240, pb=o['pk'], t0=o['tk'] - 120, br=0))
        if o['h1t']: xl.append(dict(k='hz', lab='私が見つけた H1 の山' if v > 0 else '私が見つけた H1 の谷', tf='H1', ta=o['h1t'] - 180, pa=o['h1p'], tb=o['h1t'] + 360, pb=o['h1p'], t0=o['h1t'] - 180, br=0))
        info = (f"{o['ctime']} までの 4 時間で {o['dr']:.1f} ATR4 の急{'落' if v > 0 else '騰'}（触れる前）。その後 入りの底までに {o['up']:.1f} ATR4 戻した、"
                f"M15 の転換 {'あり' if o['prev'] else 'なし'}、H1 の{'山' if v > 0 else '谷'} {'あり' if o['h1hi'] else 'なし'}。この決め方だと「{'切る' if o['cut'] else '残す'}」")
    else: info = "線に触れる前に急落が見つからない（V3 の対象外）。この決め方だと「残す」"
    head = f"前のあなたの答え「{ans}」" + (f"（{nt[:40]}）" if nt and not nt.startswith('【') else '') + "。" if ans else "新しい微妙なもの。"
    o2[e['_s']][f"{e['te']},{e['v']}"] = dict(score=0, item='V3', xl=xl, look=f"V3（7 回目）：{head}{info}。本当に悪い（切りたい）か。",
        parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']], kinds='・'.join(sorted(ks(e))),
        res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
json.dump(o2, open(p, 'w'), ensure_ascii=False, indent=1); print('出す', sum(len(x) for x in o2.values()))
