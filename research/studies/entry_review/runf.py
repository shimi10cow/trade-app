exec(open('stg9.py').read().split("N=json.load")[0])
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
N=json.load(open('p4g_VIEW_any_PTF.json'))
lab9={'03-09-10 21:00':0,'03-10-10 19:00':None,'03-11-06 22:00':0,'03-11-07 22:30':0,'10-03-30 18:45':0,'10-04-01 15:45':0,'10-06-21 14:30':0,'10-08-23 23:45':None,'10-08-24 08:00':None,'10-08-24 17:15':None,'18-03-28 02:00':0,'18-04-26 05:45':0,'18-05-08 10:45':0}
def run(v,t):
    k=T4.searchsorted(t,'right')-1
    if S4[k][1]!=v: return 0.0
    while k>0 and S4[k-1][1]==v: k-=1
    org=S4[k][2]; a=A4[HJ.searchsorted(t,'right')-1]; j=MJ.searchsorted(t,'right')-1
    return v*(Mc[j]-org)/a
rows=[]
for x in L:
    if x['label'] is None: continue
    t0=int(x['id'].split('Q')[1].split('e')[0]) if '-Q' in x['id'] else x['te']
    rows.append((x['label'],run(x['v'],t0),npull(x['v'],t0),f(x['te']),'前'))
for e in N:
    s=f(e['te'])
    if s in lab9 and lab9[s] is not None: rows.append((lab9[s],run(e['v'],e['t0']),npull(e['v'],e['t0']),s,'比較'))
for r in sorted(rows,key=lambda r:r[1]): print(r[0],round(r[1],1),r[2],r[3],r[4])
