import os,json
os.environ.update(VIEW='any',HZX='10',BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3',PTF=os.getcwd()+'/ptl4g.json')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
import datetime; f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
N=json.load(open('p4g_VIEW_any_PTF.json'))
for s in ['03-09-10 21:00','03-10-10 19:00','03-11-06 22:00','03-11-07 22:30','10-03-30 18:45','10-04-01 15:45','10-06-21 14:30','10-08-23 23:45','18-03-28 02:00','18-04-26 05:45','18-05-08 10:45']:
    e=[e for e in N if f(e['te'])==s][0]; v,t=e['v'],e['t0']
    k=T4.searchsorted(t,'right')-1
    print(s,'買' if v>0 else '売',e['line'],'H4ダウ',S4[k][1],'押し',npull(v,t),stage(v,t), 'wstart',f(wstart(v,t)),'trig',e.get('trig'))
