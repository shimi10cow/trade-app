# 12/27 (user: 「ダブルトップのネックで 4H 逆向きは、トレンドが出て一回終わるくらいの転換が起きてぶつかったってこと？それとも抜けてから逆からも入れる？」):
#  for double-bottom-neck entries where the H4 Dow was against the entry, did the H4 Dow turn to the entry side between the neck break and the entry?
#  Run inside cand_v7's set-up (DBN=2), one year per process. GONE = the entries.
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
G=[e for e in json.load(open(os.environ['GONE'])) if WIN[0][1]<=e['te']<WIN[-1][2]]
for e in G:
    v,t=e['v'],e['t0']
    k0=T4.searchsorted(t-31*1440,'right')-1; k1=T4.searchsorted(t,'right')-1
    st=[int(S4[k][1])*v for k in range(max(0,k0),k1+1)]
    print(json.dumps(dict(te=e['te'],v=v,mfe=e['mfe'],turned=any(s==1 for s in st),now=st[-1] if st else 0,kinds=e['kinds'])))
