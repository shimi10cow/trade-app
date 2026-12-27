exec(open('tlu.py').read().split("R=[]")[0])
J,h,l,c,A,L=BAR['H4']
ta,pa,tb,pb=25401390-0,1.22151,0,1.2307
import datetime
g=lambda s:int((datetime.datetime.strptime(s,'%y-%m-%d %H:%M').replace(tzinfo=datetime.UTC).timestamp())//60)
ta=g('18-04-06 14:00'); tb=g('18-04-13 18:00')
ln=lambda t:pa+(pb-pa)*(t-ta)/(tb-ta)
for k in range(J.searchsorted(g('18-04-13 12:00')),J.searchsorted(g('18-04-20 06:00'))):
    print(f(J[k]-L),'始(足の時刻)', 'L',round(l[k],5),'C',round(c[k],5),'線',round(ln(J[k]-L),5),'終値-線',round(c[k]-ln(J[k]-L),5), 'ATR',round(A[k],5))
