exec(open('barix.py').read().split("if __name__")[0])
import datetime
g=lambda s:int((datetime.datetime.strptime(s,'%y-%m-%d %H:%M').replace(tzinfo=datetime.UTC).timestamp())//60)
for name,(a,pa,b,pb,v) in {'例5':('18-04-06 14:00',1.22151,'18-04-13 18:00',1.2307,1),'例1(あなた)':('03-09-03 10:00',1.07606,'03-09-12 18:00',1.11329,1),'例3':('10-03-26 03:00',1.32658,'10-03-31 10:00',1.33819,1),'例6(2)':('18-04-19 14:00',1.24001,'18-04-26 18:00',1.22099,-1)}.items():
    print(name,'カレンダー',f(brk2('H4',g(a),pa,g(b),pb,v,bi=False) or 0),'足の本数',f(brk2('H4',g(a),pa,g(b),pb,v) or 0))
r=[r for r in PT['H4'] if f(r[2])=='18-04-06 14:00']; print([(f(x[4]),f(x[7]) if x[7] else '-') for x in r])
