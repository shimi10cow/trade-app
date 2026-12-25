import re
src=re.split(r"\n(?:exec\(\"|)G=\{tf",open('ptl8.py').read())[0]; exec(src)
import random
EX=[]
for tf in ('H4','H1'):
    g=gen(tf); g=[x for x in g if any(a<=x[2]<=b for _,a,b in WIN)]
    for i,x in enumerate(g[:-1]):
        y=g[i+1]
        if not x[5]: continue
        if x[0]==y[0] and y[6]>x[5]:
            EX.append(('redraw',tf,x,y))
        elif x[0]!=y[0] or y[4]!=x[4]:
            EX.append(('break',tf,x,y))
# overlap with your lines
def yours(tf,x):
    return [o for o in U if o['tf']==tf and abs(o['t1']-x[0])<=2*BAR[tf][5] and x[2]-BAR[tf][5]*2<=o['t2']]
print(collections.Counter((e[0],e[1]) for e in EX))
for e in EX:
    k,tf,x,y=e; L=BAR[tf][5]
    yo=yours(tf,x)
    print(k,tf,'上' if x[4]>0 else '下','起点',f(x[0]),'2点目',f(x[2]),'割れ',f(x[5]),'→次',f(y[2]),'確定',f(y[6]),'あなたの線',[(f(o['t2'])) for o in yo][:3])
