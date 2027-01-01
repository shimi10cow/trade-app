# 1/1 tlfam6（急な線も記録）: あなた「3 に進む」（③：線の足がもう転換してきている時、最初にできた角度のない 1 点目・2 点目の線は使わない）。
#  12/27 tlfam の「立場」と「転換の段階」を、今の 6 通貨の枝の入り（dup==1・H4 自分の向き 4・6 波・H1 MA クロス済み）の根拠の H1 TL（触れた時＋後で届いた）に付ける。
#   立場：1本だけ／一番新しい（古い線も生きている）／緩い方・急な線は割れた（後から引いた急な同じ向きの線が入りの前に割れた）／緩い方・急な線は生きている
#   段階：線の 2 点目（緩い方は急な線の 2 点目）の後に始まった逆の動き。A 転換なし・B 下の足だけ転換・C 線の足で 1 波・D 1・2・3 波・E それ以上
#  出力 results/<dir>/tlfam6.json {"te,v": [{t1,t2,pos,stage}]}。使い方：python3 tlfam6.py AUDJPY
import os, json, sys
SYM_ = sys.argv[1]; os.environ['SYM'] = SYM_
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 LINESW=1 BOTRESET=1 NOBLOCK=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/tlfam.py').read()
exec('LO = ' + src.split('LO = ')[1].split('out = []')[0].replace("DWF[", "DWF6["))
DWF6 = {tf: json.load(open(f'review/data/dow_{SYM_}_{tf}.json')) for tf in ('M15', 'H1', 'H4', 'D1')}
ER = '/home/user/trade-app/research/studies/entry_review'
D = {'EURUSD': 'eu21c', 'EURJPY': 'ej21', 'CADJPY': 'cj21', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'USDCHF': 'uf21'}[SYM_]
A = json.load(open(f'{ER}/results/{D}/all.json')); GL = json.load(open(f'{ER}/results/{D}/grlate.json'))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
E = [e for e in A if e['dup'] == 1 and own(e, 'H4') in (4, 6) and e['ma'].get('x')]
out = {}; miss = 0; tot = 0
for e in E:
    v, t0 = e['v'], e['t0']
    G = [x for x in (e.get('gx') or []) + GL.get(f"{e['te']},{e['v']}", []) if 'p1' in x and x['k'].endswith('H1')]
    if not G: continue
    R_ = []
    for g in G:
        tot += 1
        rr = [s for s in PT['H1'] if s[6] == v and abs(s[2] - g['t1']) <= 60 and abs(s[4] - g['t2']) <= 60]
        if not rr: miss += 1; continue
        r = rr[0]; t = g.get('at', t0); fam = [s for s in PT['H1'] if s is not r and s[6] == v and s[0] <= t]
        newer = [s for s in fam if s[0] > r[0] and v * slope(s) > v * slope(r)]
        nb = [s for s in newer if s[7] and s[7] <= t]
        sp = None
        if nb: pos = '緩い方・急な線は割れた'; sp = max(nb, key=lambda s: s[7]); w0 = sp[4]
        elif newer: pos = '緩い方・急な線は生きている'; w0 = r[4]
        elif any(s[0] < r[0] and s[1] > t and not (s[7] and s[7] <= t) for s in fam): pos = '一番新しい'; w0 = r[4]
        else: pos = '1本だけ'; w0 = r[4]
        R_.append(dict(t1=int(r[2]), t2=int(r[4]), pos=pos, stage=cstage('H1', v, w0, t)[0], steep=[int(sp[2]), float(sp[3]), int(sp[4]), float(sp[5]), int(sp[7])] if sp else None))
    out[f"{e['te']},{e['v']}"] = R_
json.dump(out, open(f'{ER}/results/{D}/tlfam6.json', 'w'), ensure_ascii=False); print(SYM_, len(out), '線', tot, '見つからない', miss)
