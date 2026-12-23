import sys,json,numpy as np,pandas as pd,html
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/leveltype2.py').read().split("if __name__")[0])

def svg(tf,s,t,days,W=640,H=260):
    rule={'H1':'1h','H4':'4h'}[tf]; mins={'H1':60,'H4':240}[tf]; J,h,l,c,_=bars(rule,mins)
    i0=J.searchsorted(t-days*1440); i1=J.searchsorted(t+days*0.3*1440); hh,ll=h[i0:i1].max(),l[i0:i1].min(); n=i1-i0
    X=lambda k:10+k*(W-20)/n; Y=lambda p:10+(hh-p)/(hh-ll)*(H-30); o=[]
    a=a4(t); xx=ext(s,t,8); o.append(f'<rect x="0" y="{Y(xx+0.3*a)}" width="{W}" height="{Y(xx-0.3*a)-Y(xx+0.3*a)}" fill="#a855f7" opacity=".15"/>')
    S=st(tf,t)
    for p in {r[2] for r in DW[tf]['st'][:SK[tf].searchsorted(t,'right')] if r[0]>=t-days*1440 and r[2] and r[2]!=S[2]}:
        if ll<p<hh: o.append(f'<line x1="0" x2="{W}" y1="{Y(p)}" y2="{Y(p)}" stroke="green" stroke-width=".7" opacity=".6"/>')
    if S[2] and ll<S[2]<hh: o.append(f'<line x1="0" x2="{W}" y1="{Y(S[2])}" y2="{Y(S[2])}" stroke="orange" stroke-dasharray="5 3"/>')
    for k in range(n): o.append(f'<line x1="{X(k)}" x2="{X(k)}" y1="{Y(h[i0+k])}" y2="{Y(l[i0+k])}" stroke="{"#16a34a" if c[i0+k]>=c[i0+k-1] else "#dc2626"}" stroke-width="1.2"/>')
    for r in piv(tf,t,t-days*1440):
        k=J.searchsorted(r[2])-i0
        if 0<=k<n: o.append(f'<circle cx="{X(k)}" cy="{Y(r[3])}" r="3" fill="{"red" if r[1]>0 else "blue"}"/>')
    e=J.searchsorted(t)-i0; o.append(f'<line x1="{X(e)}" x2="{X(e)}" y1="0" y2="{H}" stroke="purple"/>')
    o.append(f'<text x="12" y="{H-4}" font-size="12">{tf} {"買" if s>0 else "売"} {html.escape(str(kinds(tf,s,t)))}</text>')
    return f'<svg width="{W}" height="{H}" style="background:#fff;border:1px solid #ccc">'+''.join(o)+'</svg>'
args=sys.argv[1:]
open(f'{SP}/lv/check.html','w').write('<meta charset=utf8><body style="margin:0">'+''.join('<div>'+svg('H4',int(a.split(':')[0]),int(a.split(':')[1]),60)+svg('H1',int(a.split(':')[0]),int(a.split(':')[1]),8)+'</div>' for a in args))
