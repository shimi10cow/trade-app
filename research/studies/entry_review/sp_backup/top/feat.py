import os,json
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1')
src=open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0]
exec(src)
import datetime
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
for x in L:
    if x['label'] is None: continue
    v=x['v']; te=x['te']; t0=int(x['id'].split('Q')[1].split('e')[0]); a4=A4[HJ.searchsorted(t0,'right')-1]
    i0,ie=MJ.searchsorted(t0-4*60),MJ.searchsorted(te,'right')-1
    ext=(Ml if v>0 else Mh)[i0:ie+1]; ex=ext.min() if v>0 else ext.max()
    run=v*(Mc[ie]-ex)/a4                                  # how far price has gone from the pullback extreme to the entry
    j1=MJ.searchsorted(t0-24*60); seg=(Mh if v>0 else Ml)[j1:i0+1]
    imp=v*((seg.max() if v>0 else seg.min())-ex)/a4      # the move into the area over the last 24 h (size of the pullback leg)
    k1=MJ.searchsorted(t0-12*60); s2=(Mh if v>0 else Ml)[k1:i0+1]; imp12=v*((s2.max() if v>0 else s2.min())-ex)/a4
    print(x['label'],f(te),'入るまで',round(run,2),'ATR','| 押しの勢い24h',round(imp,2),'12h',round(imp12,2),'| 待ち',round((te-t0)/60,1),'h')
