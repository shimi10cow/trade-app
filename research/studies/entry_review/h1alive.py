exec(open('hzx.py').read().split("seen={}")[0])
import datetime;f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
def tr(tf,t): k=SK[tf].searchsorted(t,'right')-1; return DW[tf]['st'][k][1] if k>=0 else 0
AL=json.load(open(D+'user/answer_labels_20261225.json'))
V=json.load(open(D+'check/check_20261225_viewopp15.json'))['look']
items=[(x['id'],x['v'],x['te'],x['label']) for x in AL]+[(x['id'],x['s'],None,LAB[x['id']]) for x in V if LAB.get(x['id']) is not None]
for iid,v,te,l in items:
    t0=int(iid.split('Q')[1].split('e')[0]); te=te or int(iid.split('e')[-1].split(':')[0]) if 'e' in iid else t0
    h4=tr('H4',t0)
    alive=[r for r in PT['H1'] if r[6]==-v and r[2]>=t0-5*1440 and r[0]<=te and not (r[7] and r[7]<=te)]
    if h4==-v or alive: print(l, f(te),'買' if v>0 else '売','H4ダウ' ,'逆' if h4==-v else '同', '| 逆向きの H1 推進TL が生きている',len(alive))
