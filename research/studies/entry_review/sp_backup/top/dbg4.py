exec(open('mkptl4.py').read().split("if __name__")[0])
import datetime
g=lambda s:int((datetime.datetime.strptime(s,'%y-%m-%d %H:%M').replace(tzinfo=datetime.UTC).timestamp())//60)
J,h,l,c,A,L=BAR['H4']
for s in ('10-05-06 14:00','10-05-10 14:00','10-05-13 10:00','10-05-17 06:00'):
    j=J.searchsorted(g(s)+L); print(s, f(J[j]-L), 'H',h[j],'frac',frac(h,j,-1), 'max nearby',h[j-2:j+3])
