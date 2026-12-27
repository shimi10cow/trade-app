import sys,os,datetime,json
os.environ['SNAP']='1'
def run(p,c):
    sys.argv=['x',p,c]; g={}; exec(open('long20/tleval5.py').read(),g); return {(o['tf'],o['t1'],o['t2']):o for o,T in g['MISS']},g
A,_=run('gad_ptl.json','gad_ctl.json'); B,g=run('gbd_ptl.json','gbd_ctl.json')
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
DOW=g['DOW']; FR=g['FR']
for k in B:
    if k in A: continue
    o=B[k]; tf=o['tf']; JJ,Op,H,L,Cl,AA,bar=FR[tf]; (ta,pa),(tb,pb)=sorted([(o['t1'],o['p1']),(o['t2'],o['p2'])]); a=JJ.searchsorted(ta,'right')-1; b=JJ.searchsorted(tb,'right')-1
    up=pb>pa; kind=-1 if up else 1
    btw=[r for r in DOW[tf] if r[1]==kind and ta+bar<r[2]<tb-bar]
    d=[round(((r[3]-(pa+(pb-pa)*(JJ.searchsorted(r[2],'right')-1-a)/(b-a)))*(1 if up else -1))/AA[JJ.searchsorted(r[2],'right')-1],1) for r in btw]
    print('消えた',tf,f(ta),'→',f(tb),'間のダウの点の内側',d)
