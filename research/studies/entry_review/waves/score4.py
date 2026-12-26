# 12/26: buy/sell view score on the DWV items. Answers = the user's final points, by view, only counts that start (起点 or 1)
# inside the item; points before that are mid-count and not judged. 保留 (the user was unsure) is left out.
import json, sys, unicodedata, pandas as pd
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths
SP=paths.OUT+'/'; RS=paths.RES+'/'; DB=paths.DB+'/'
SNAP=[a for a in sys.argv[1:] if not a.startswith('-')] or ['20261226m']
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%m-%d %H:%M')
def load(f):
    out={}
    for ln in open(DB+f):
        ln=ln[ln.find('{'):]
        try: o=json.loads(ln)
        except Exception: continue
        out[o['id']]=o
    return out
num=lambda s: unicodedata.normalize('NFKC',str(s)).replace('（仮）','').replace('(仮)','').strip()
L={it['id']:it for f in ['chk_dwv1.json','chk_dwv2.json','chk_dwv3.json','chk_dwv4.json','chk_dwv5.json','chk_dwv6.json','chk_dwv7.json','chk_dwv8.json','chk_dwc1.json'] for it in json.load(open(RS+f))['look']}
objs=[]; notes={}
for sn in SNAP:
    for o in load(f'areas_{sn}.jsonl').values(): objs+=[x for x in (o.get('data') or {}).get('objs',[]) if isinstance(x,dict)]
    for k,o in load(f'whynot_{sn}.jsonl').items(): notes[k]=(o.get('data') or {}).get('note')
TOL={'W1':10080,'D1':2*1440,'H4':480,'H1':120}
# said in the comment, not placed: H4 2016 「売りは 4 番の所を起点にしてカウントし直す」 → the sell seeds after it are replaced
EXTRA={'EURUSD-DWV6-H4-2005-02-08':[(1,'3','2005-02-18 03:00'),(1,'4','2005-02-18 19:00'),(1,'5','2005-02-23 11:00'),(1,'6','2005-02-25 19:00'),(1,'7','2005-02-28 11:00')],   # 「3・4 をカウントしない、1 個ずつずらす」
       'EURUSD-DWV-H4-2016-10-15':[(-1,'起点','2016-11-09 11:00'),(-1,'1','2016-11-14 23:00'),(-1,'2','2016-11-15 15:00'),(-1,'3','2016-11-18 23:00'),(-1,'4','2016-11-22 15:00'),(-1,'5','2016-11-24 15:00')]}
DROP={'EURUSD-DWV6-H4-2005-02-08':lambda u: u[0]>0 and u[1] in ('3','4','5','6','7'),
      'EURUSD-DWV-H4-2016-10-15':lambda u: u[0]<0 and u[2]>=24644820}
HOLD={'EURUSD-DWV-D1-2012-08-01':{(1,'4')}}
# 12/26: the same place answered again in a later item (DWV8, after the Dow fix): inside the later item's span the later answer wins
LATER={'EURUSD-DWV6-H1-2005-03-02':'EURUSD-DWV8-H1-2005-03-11','EURUSD-DWV6-H1-2019-01-15':'EURUSD-DWV8-H1-2019-01-22','EURUSD-DWV2-H4-2024-02-02':'EURUSD-DWV8-H4-2024-02-14'}                              # user unsure (結果論かも / 10-03 でもいい)
def fromstart(ms, a):
    # by view: drop points before the first 起点 / 1 inside the item
    out=[]
    for v in (1,-1):
        mv=sorted([m for m in ms if m[0]==v], key=lambda m:m[2]); ok=False
        for m in mv:
            if m[1] in ('起点','1'): ok=True
            if ok: out.append(m)
    return out
MK={tf:json.load(open(SP+f'vwave_{tf}.json')) for tf in ('W1','D1','H4','H1')}
SUPER={'EURUSD-DWV-W1-2022-09-01','EURUSD-DWV-D1-2004-12-01','EURUSD-DWV-D1-2006-08-15','EURUSD-DWV3-D1-2006-10-13','EURUSD-DWV4-D1-2006-10-13','EURUSD-DWV4-H4-2017-06-20','EURUSD-DWV3-H4-2017-07-12',
       'EURUSD-DWV2-D1-2011-05-04','EURUSD-DWV3-D1-2011-05-04','EURUSD-DWV-H4-2021-03-01','EURUSD-DWV3-D1-2018-02-16','EURUSD-DWV2-D1-2004-12-30','EURUSD-DWV-D1-2012-08-01'}   # 12/26: re-answered under the nested count (DWV5, all 全部合ってる)   # answered again in a later item (DWV2): the later answer wins
V='-v' in sys.argv; tot=[0,0,0]; per={}
for cid,it in L.items():
    if cid in SUPER: continue
    mine=[x for x in objs if x.get('chk')==cid and x.get('src')=='dw' and not x.get('no')]
    if not mine and not notes.get(cid): continue                         # not looked at
    tf=cid.split('-')[2]; a=int((pd.Timestamp(it['when'])-pd.Timestamp(0))//pd.Timedelta('1min')); b=it['t']
    U=[(x.get('vw',1),num(x['note']),x['t1']) for x in mine]
    if cid in LATER:
        nw=L[LATER[cid]]; na=int((pd.Timestamp(nw['when'])-pd.Timestamp(0))//pd.Timedelta('1min')); U=[u for u in U if not na<=u[2]<=nw['t']]; b=min(b,na-1)
    U=[u for u in U if not DROP.get(cid,lambda u:False)(u)]+[(v,t,int((pd.Timestamp(s)-pd.Timestamp(0))//pd.Timedelta('1min'))) for v,t,s in EXTRA.get(cid,[])]
    U=[u for u in fromstart(U,a) if (u[0],u[1]) not in HOLD.get(cid,set())]
    M=[(m['vw'],num(m['txt']),m['t']) for m in MK[tf] if a-TOL[tf]<=m['t']<=b and '途中' not in m['txt']]
    M=[m for m in fromstart(M,a) if (m[0],m[1]) not in HOLD.get(cid,set())]
    hit=[u for u in U if any(m[0]==u[0] and m[1]==u[1] and abs(m[2]-u[2])<=TOL[tf] for m in M)]
    ext=[m for m in M if not any(m[0]==u[0] and m[1]==u[1] and abs(m[2]-u[2])<=TOL[tf] for u in U)]
    r=per.setdefault(tf,[0,0,0]); r[0]+=len(hit); r[1]+=len(U); r[2]+=len(ext)
    if V and (len(hit)<len(U) or ext):
        f=lambda xs:' '.join(f"{d(x[2])}{'買' if x[0]>0 else '売'}{x[1]}" for x in sorted(xs,key=lambda x:x[2]))
        print(cid[11:], f'{len(hit)}/{len(U)}', '| 合わない:', f([u for u in U if u not in hit]), '| 自動だけ:', f(ext))
print({k:f'{v[0]}/{v[1]} 余分{v[2]}' for k,v in per.items()}, '計', sum(v[0] for v in per.values()),'/',sum(v[1] for v in per.values()), '余分', sum(v[2] for v in per.values()))
