import sys,os,datetime,json
os.environ['SNAP']='1'
def run(p,c):
    sys.argv=['x',p,c]; g={}; exec(open('long20/tleval5.py').read(),g); return g
g0=run('i0d_ptl.json','i0d_ctl.json'); g1=run('i1d_ptl.json','i1d_ctl.json')
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
M0={(o['tf'],o['t1'],o['t2']) for o,T in g0['MISS']}
FR=g1['FR']; late=0; none=0; other=0
for o,T in g1['MISS']:
    k=(o['tf'],o['t1'],o['t2'])
    if k in M0: continue
    JT=FR[o['tf']][0]; gg=lambda t:JT.searchsorted(t,'right')-1; a4=g1['A4'][g1['J'].searchsorted(T,'right')-1]
    def vv(r,t): a,b=gg(r[2]),gg(r[4]); return r[3]+(r[5]-r[3])*(gg(t)-a)/max(1,b-a) if b>a else 1e9
    hit=[r for tf,r in g1['AU'] if max(abs(vv(r,o['t1'])-o['p1']),abs(vv(r,o['t2'])-o['p2']))/a4<=0.3]
    if not hit: none+=1; st='同じ線がない'
    elif min(r[0] for r in hit)>T: late+=1; st=f"線は出るが遅い（割れ {f(T)}、線が出る {f(min(r[0] for r in hit))}）"
    else: other+=1; st='その他'
    print('消えた',o['tf'],f(o['t1']),'→',f(o['t2']),st)
print('遅い',late,'同じ線がない',none,'その他',other)
