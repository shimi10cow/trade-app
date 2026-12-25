import os,json,collections
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
K=json.load(open('view_any.json'))
def tr(tf,t): k=SK[tf].searchsorted(t,'right')-1; return DW[tf]['st'][k][1] if k>=0 else 0
def ctb(v,t,tf,bk): return any(r[6]==-v and r[7] and t-bk<=r[7]<=t for r in PT[tf])     # opposite propulsion TL broken recently (turn)
def own_alive(v,t,tf): return any(r[6]==v and r[0]<=t<r[1] and not (r[7] and r[7]<=t) for r in PT[tf])
rows=[]
for e in K:
    v,t=e['v'],e['t0']; u=uview(t)
    lab='同じ' if u==v else ('様子見' if u==0 else ('逆' if u==-v else 'なし'))
    F=dict(H4=tr('H4',t)==v, D1=tr('D1',t)==v, H1=tr('H1',t)==v, 転換H4=ctb(v,t,'H4',10*1440), 転換D1=ctb(v,t,'D1',30*1440),
           転換H1=ctb(v,t,'H1',3*1440), 水平=('砦' in e['line'] or '高値' in e['line'] or '出入口' in e['line'] or '2回' in e['line']))
    rows.append((lab,F))
print('全部',collections.Counter(l for l,_ in rows))
for k in rows[0][1]:
    for val in (True,False):
        c=collections.Counter(l for l,F in rows if F[k]==val); n=sum(c.values())
        print(f"{k}={'○' if val else '×'}: {n} 件  同じ {c['同じ']}（{100*c['同じ']/max(1,n):.0f}%） 様子見 {c['様子見']} 逆 {c['逆']}")
print('--- 組み合わせ（H4・H1・転換H4/D1）')
cc=collections.defaultdict(collections.Counter)
for l,F in rows: cc[(F['H4'],F['H1'],F['転換H4'] or F['転換D1'])][l]+=1
for k,c in sorted(cc.items(),key=lambda x:-sum(x[1].values())):
    n=sum(c.values()); print(f"H4{'○' if k[0] else '×'} H1{'○' if k[1] else '×'} 転換{'○' if k[2] else '×'}: {n} 件 同じ {c['同じ']}（{100*c['同じ']/n:.0f}%） 様子見 {c['様子見']} 逆 {c['逆']}")
out=[]
for e,(l,F) in zip(K,rows):
    if F['H4'] or (F['H1'] and (F['転換H4'] or F['転換D1'])): out.append(e)
json.dump(out,open('view_rule.json','w'))
c=collections.Counter(l for e,(l,F) in zip(K,rows) if e in out); print('ルール',len(out),dict(c))
