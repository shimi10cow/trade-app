import os,json
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
import datetime
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
S1=DW['H1']['st']
def tr(tf,t): k=SK[tf].searchsorted(t,'right')-1; return DW[tf]['st'][k][1] if k>=0 else 0
for x in L:
    if x['label']!=1: continue
    v=x['v']; t0=int(x['id'].split('Q')[1].split('e')[0])
    if tr('H4',t0)==v: continue
    # your view turned when?
    p=[e for e in EV if e[0]<=t0]; tv=p[-1][0] if p else None
    br=[(tf,f(r[7])) for tf in ('D1','H4','H1') for r in PT[tf] if r[6]==-v and r[7] and t0-20*1440<=r[7]<=t0]
    P=[r for r in P4[:PK['H4'].searchsorted(t0,'right')] if r[2]>=t0-25*1440]
    print(f"{f(x['te'])} {'買' if v>0 else '売'} 目線の切替 {f(tv) if tv else '-'} | H4 {tr('H4',t0)} H1 {tr('H1',t0)} 日足 {tr('D1',t0)} | 逆TL割れ {br[-4:]}")
    print('   H4 山谷',' '.join(('高' if r[1]>0 else '安')+f(r[2])+f"({r[3]:.4f})" for r in P[-6:]))
