import os,json,re,glob
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
D='/home/user/trade-app/research/studies/entry_review/trendline_data/'
LAB={x['id']:x['label'] for x in json.load(open(D+'user/answer_labels_20261225.json'))}
LAB.update({k:v for k,v in zip([x['id'] for x in json.load(open(D+'check/check_20261225_viewopp15.json'))['look']],[0,1,0,1,0,0,-1,-1,-1,1,1,None,None,None,None])})
seen={};
for f in sorted(glob.glob(D+'check/*.json')):
    for x in json.load(open(f)).get('look',[]):
        if LAB.get(x['id']) is None: continue
        for r in x.get('pts',[]):
            if r['k']!='水平線': continue
            for c in r['c']:
                m=re.search(r'(\d\.\d{4,5})',c['t']+' '+c.get('d',''))
                if m: seen[(x['id'],c['t'])]=(x,float(m.group(1)),c['t'])
def cross(t0,L,days):
    j=HJ.searchsorted(t0,'right')-1; i=HJ.searchsorted(t0-days*1440)
    s=np.sign(Hc[i:j-2]-L); return int((np.diff(s)!=0).sum())
import collections; R=collections.defaultdict(list)
for (iid,_),(x,L,t) in seen.items():
    t0=int(iid.split('Q')[1].split('e')[0]); k=t.split(' ',1)[1] if ' ' in t else t
    R[(LAB[iid],k.split()[1] if len(k.split())>1 else k)].append(cross(t0,L,30))
for k in sorted(R): print(k, sorted(R[k]))
print('---')
for (iid,_),(x,L,t) in seen.items():
    if '2回' in t or '砦' in t:
        t0=int(iid.split('Q')[1].split('e')[0]); c=[c for r in x['pts'] if r['k']=='水平線' for c in r['c'] if c['t']==t][0]
        ln=[l for l in x.get('lns',[]) if abs((l.get('p1') or 0)-L)<1e-4]
        age=[(t0-l['t1'])/1440 for l in ln if l.get('t1')]
        print(LAB[iid],x['when'],t,'線の始まりから',[round(a) for a in age],'日  30日の横切り',cross(t0,L,30))
