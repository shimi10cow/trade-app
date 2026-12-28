# 12/28 (user: 「うだうだしてるだの、動きが速いだの、直近の。気になるところを上げて。いろんなカテゴリーで 100 ぐらい。今どっちのルールでも入らないやつとか、
#  1.9 の方が遅くなるパターンとかも。水平線の根拠とかは全部新しいルールで」): measures on the 4-year new-trigger runs (scratchpad trign/ = 0.5 ATR4, trign_m/ = 1.9 ATR7).
#  Run inside cand_v7's set-up with the runs' flags. Per touch (v, t0): er = how straight price came in (|net| / path of M15 closes, 12 h before the touch; low = うだうだ),
#  imp = 12 h move into the line (ATR4), ov = how far beyond the line before the entry (ATR4), for touches no run entered: fav / adv = best / worst move in 2 days from the line (ATR4)
#  and the grounds (same record as gx). → scratchpad zzfeat.json
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
SP='/tmp/claude-0/s/784052288241/scratchpad'; YS=(2010,2013,2017,2023)
A={(e['v'],e['t0']):e for y in YS for e in json.load(open(f'{SP}/trign/wide_{y}.json'))}
B={(e['v'],e['t0']):e for y in YS for e in json.load(open(f'{SP}/trign_m/wide_{y}.json'))}
LA={(x['v'],x['t0']):x for y in YS for x in json.load(open(f'{SP}/trign/wide_{y}_diag.json'))['log'] if x.get('why')=='入らず'}
LB={(x['v'],x['t0']):x for y in YS for x in json.load(open(f'{SP}/trign_m/wide_{y}_diag.json'))['log'] if x.get('why')=='入らず'}
def meas(v,t0,lv,a4,te=None):
    i=int(MJ.searchsorted(t0,'right'))-1; k=max(0,MJ.searchsorted(t0-12*60)); c=Mc[k:i+1]
    er=float(abs(c[-1]-c[0])/max(1e-9,abs(np.diff(c)).sum()))
    s=(Mh if v>0 else Ml)[k:i+1]; x=(Ml if v>0 else Mh)[i-3:i+1]; x=float(x.min() if v>0 else x.max())
    imp=float(v*((s.max() if v>0 else s.min())-x)/a4)
    d=dict(er=round(er,2),imp=round(imp,2))
    if te is not None:
        j=max(i+1,int(MJ.searchsorted(te,'right'))); w=(Ml if v>0 else Mh)[i:j]; d['ov']=round(float(max(0,v*(lv-(w.min() if v>0 else w.max())))/a4),2)
    else:
        j=max(i+2,int(MJ.searchsorted(t0+2*1440,'right'))); f_=(Mh if v>0 else Ml)[i+1:j]; a_=(Ml if v>0 else Mh)[i+1:j]
        d['fav']=round(float(v*((f_.max() if v>0 else f_.min())-lv)/a4),2); d['adv']=round(float(v*(lv-(a_.min() if v>0 else a_.max()))/a4),2)
        G=grounds(v,t0,x,a4); pr=lambda g: float(g[2]) if g[2] is not None else float(g[3][3]+(g[3][5]-g[3][3])*(t0-g[3][2])/max(1,g[3][4]-g[3][2]))
        d['gx']=[dict(k=g[1],p=float(g[2])) if g[0]=='hz' else dict(k=g[1],t1=int(g[3][2]),p1=float(g[3][3]),t2=int(g[3][4]),p2=float(g[3][5])) for g in G if abs(pr(g)-lv)<=0.3*a4]
    return d
out={}
for key in set(A)|set(B):
    e=A.get(key) or B.get(key); out[f'{key[0]},{key[1]}']=meas(e['v'],e['t0'],e['lv'],e['a4'],min(x['te'] for x in (A.get(key),B.get(key)) if x))
nt=[k for k in set(LA)&set(LB) if k not in A and k not in B]
for key in nt:
    x=LA[key]; out[f'{key[0]},{key[1]}']=dict(meas(x['v'],x['t0'],x['lv'],x['a4']),touch=1,trig=x['trig'],line=x['line'],lv=x['lv'],a4=x['a4'],trigB=LB[key]['trig'])
json.dump(out,open(f'{SP}/zzfeat.json','w'),default=float); print('zzfeat',len(out),len(nt))
