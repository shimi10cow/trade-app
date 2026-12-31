# 12/31 grlate: あなた「（触れた後に届いて反発した線が根拠に入らないのは）入れなおかしいやろ。普通に考えて入れて。それだけ修正して全部で結果出して」。
#  入る場所・時刻は変わらないので 20 年はやり直さない。今の入り（dup==1、H4 自分の向き 4・6 波）ごとに、触れた M15 の足〜入る M15 の足の 1 本ずつで、
#  cand_v7 の grounds()（触れた時と同じ判定：その足の高値（売り）・安値（買い）が線から 0.3 ATR4 以内）を呼び、まだ根拠にない線を足す。
#  出力 results/<dir>/grlate.json：{"te,v": [足した gx, ...]}。使い方：python3 grlate.py SYM DIR
import os, sys, json
SYM, DIR = sys.argv[1], sys.argv[2]
os.chdir('/tmp/claude-0/s/784052288241/scratchpad'); os.environ['SYM'] = SYM
WIDE = [l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA', '')
for kv in (WIDE + ' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 LINESW=1 BOTRESET=1 NOBLOCK=1').split():
    k, v = kv.split('='); os.environ[k] = v
exec(open('long20/cand_v7.py').read().split("for name,a,b in WIN: E_+=episodes")[0])
R = f'/home/user/trade-app/research/studies/entry_review/results/{DIR}'
A = json.load(open(f'{R}/all.json'))
own4 = lambda e: (((e.get('lab') or {}).get('H4') or {}).get('own') or {}).get('n')
out = {}; n = 0
for e in A:
    if e['dup'] != 1 or own4(e) not in (4, 6): continue
    v = e['v']; have = {(g['k'], round(g.get('p', g.get('p1', 0)), 3)) for g in e.get('gx') or []}; haveK = {g['k'] for g in e.get('gx') or []}
    i0, i1 = MJ.searchsorted(e['t0']), MJ.searchsorted(e['te'], 'right'); add = []
    for i in range(i0, i1):
        t = int(MJ[i]); a4 = A4[HJ.searchsorted(t, 'right') - 1]; x = float((Mh if v < 0 else Ml)[i])
        for g in grounds(v, t, x, a4):
            if g[0] == 'hz':
                key = (g[1], round(float(g[2]), 3))
                if key in have or any(a['k'] == g[1] and abs(a['p'] - g[2]) < 0.3 * a4 for a in add if 'p' in a): continue
                add.append(dict(k=g[1], p=float(g[2]), at=t, **GEV.get((g[1], round(float(g[2]), 5)), {})))
            else:
                if g[1] in haveK or any(a['k'] == g[1] for a in add): continue
                add.append(dict(k=g[1], t1=int(g[3][2]), p1=float(g[3][3]), t2=int(g[3][4]), p2=float(g[3][5]), at=t))
    n += 1
    if add: out[f"{e['te']},{v}"] = add
json.dump(out, open(f'{R}/grlate.json', 'w'), ensure_ascii=False)
print(SYM, '入り', n, '根拠が増えた', len(out))
