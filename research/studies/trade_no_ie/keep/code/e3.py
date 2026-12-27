from bt5 import *
e=D['EURUSD']; g=np.stack([px('EURUSD',W,JS,h*60) for h in range(6,31)],1); at=pd.Series(np.nanmax(g,1)-np.nanmin(g,1),W).rolling(14).mean()*1.06; q=(e.diff()/at).shift(1)
for n,w in(('木',(3,)),('木金',(3,4)),('月火水',(0,1,2))): run('前日-1ATR '+n,'EURUSD',-1,{d for d in C if q.get(d,0)<=-1 and d.weekday() in w},LD,900,960,2.0)
