"""12/24 user: a line belongs to the highest timeframe whose Dow recognises both of its points (a pivot of that TF, same price, its bar
covering the point, known by the time the line is shown). Lines whose points only a lower TF sees move down; lines no TF's Dow sees are
dropped. Same line in two TFs: kept once. argv: in.json out.json"""
import sys,json,collections
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
B={'D1':1440,'H4':240,'H1':60,'M15':15}; ORD=['D1','H4','H1','M15']
PV={}
for tf in ORD:
    d=collections.defaultdict(list)
    for r in json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['piv']: d[round(r[3],5)].append((r[2],r[4],r[1]))
    PV[tf]=d
def find(tf,t,p,bx,known,kind):
    for a,k,kd in PV[tf].get(round(p,5),()):
        if kd==kind and k<=known and a<t+bx and t<a+B[tf]: return a
    return None
D=json.load(open(sys.argv[1])); out={tf:[] for tf in ORD}; seen=collections.defaultdict(list); st=collections.Counter()
for tf0 in ORD:
    for r in D.get(tf0,[]):
        kind=-1 if (r[6]>0)==(r[3]<r[5] or True) else 1
        # point kind: a rising support (or the lows of a down-trend correction line) joins lows; otherwise highs
        kind=-1 if r[3]<r[5] else 1
        lv=None
        for tf in ORD:
            a=find(tf,r[2],r[3],B[tf0],r[0],kind); b=find(tf,r[4],r[5],B[tf0],r[0],kind) if a is not None else None
            if a is not None and b is not None and a<b: lv=(tf,a,b); break
        if not lv: st[(tf0,'消す')]+=1; continue
        tf,a,b=lv; key=(tf,r[3],r[5])
        if any(r[0]<t and f<r[1] for f,t in seen[key]): st[(tf0,'重複')]+=1; continue
        seen[key].append((r[0],r[1])); st[(tf0,'→'+tf)]+=1
        out[tf].append([r[0],r[1],int(a),r[3],int(b),r[5],r[6],r[7]])
for tf in ORD: out[tf].sort()
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
for tf0 in ORD: print(tf0,{k[1]:v for k,v in st.items() if k[0]==tf0})
