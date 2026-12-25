exec(open('tlu.py').read().split("R=[]")[0])
R=json.load(open('tlu.json'))
import numpy as np
rows=[]
for o,v,same in R:
    if not same: continue
    tf=o['tf']; L=BAR[tf][5]
    ub=brk(tf,o['t1'],o['p1'],o['t2'],o['p2'],v)          # your line: first close beyond
    # the auto line with the same origin whose 2nd point is nearest yours
    r=min(same,key=lambda r:abs(r[4]-o['t2']))
    ab=r[7]
    sl_u=(o['p2']-o['p1'])/(o['t2']-o['t1']); sl_a=(r[5]-r[3])/(r[4]-r[2])
    rows.append(dict(tf=tf,v=v,t1=f(o['t1']),u2=f(o['t2']),a2=f(r[4]),d2=(o['t2']-r[4])/L,ub=ub,ab=ab,ratio=sl_u/sl_a if sl_a else None,n=len(same)))
c=collections.Counter()
for x in rows:
    c[(x['tf'],'2点目が同じ' if abs(x['d2'])<=2 else ('あなたの2点目が後' if x['d2']>0 else 'あなたの2点目が前'))]+=1
print(c)
print('同じ起点の自動の線の本数', collections.Counter(min(x['n'],5) for x in rows))
for x in rows:
    if abs(x['d2'])>2:
        d=None if not(x['ub'] and x['ab']) else (x['ub']-x['ab'])/1440
        print(x['tf'],'上' if x['v']>0 else '下',x['t1'],'あなた2点目',x['u2'],'自動',x['a2'],'傾き比',round(x['ratio'],2) if x['ratio'] else '-','割れ あなた',f(x['ub']) if x['ub'] else '-','自動',f(x['ab']) if x['ab'] else '-', f'差{d:+.1f}日' if d is not None else '')
