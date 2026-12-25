exec(open('mkcon.py').read().split("look=[]\ndef gl")[0])
C=json.load(open('review/data/check_EURUSD.json'))['look']
ans=[0,None,0,0,1,1,0,None,None,0,None,0]
p='/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'; LL=json.load(open(p)); have={x['id'] for x in LL}
_S1=DW['H1']['st']
def h1tr(t): k=SK['H1'].searchsorted(t,'right')-1; return _S1[k][1] if k>=0 else 0
def ctb(v,t,tf,bk): return any(r[6]==-v and r[7] and t-bk<=r[7]<=t for r in PT[tf])
SD=DW['D1']['st']
def d1tr(t): k=SK['D1'].searchsorted(t,'right')-1; return SD[k][1] if k>=0 else 0
for x,a in zip(C,ans):
    te=int(x['id'].split('e')[-1]); t0=int(x['id'].split('K')[1].split('e')[0]); v=x['s']
    rule=(h4tr(t0)==v) or (h1tr(t0)==v and (ctb(v,t0,'H4',10*1440) or ctb(v,t0,'D1',30*1440)))
    # opposing propulsion TL ahead (H4/D1) within 1 ATR
    a4=A4[HJ.searchsorted(t0,'right')-1]; px=Mc[MJ.searchsorted(te,'right')-1]
    opp=[(tf,round(v*(lv_at(r,te)-px)/a4,1)) for tf in ('H4','D1') for r in PT[tf] if r[6]==-v and r[0]<=te<r[1] and (not r[7] or r[7]>te) and 0<=v*(lv_at(r,te)-px)<=1.5*a4]
    print(x['kind'],x['when'],'買' if v>0 else '売','答',a,'H4',h4tr(t0),'H1',h1tr(t0),'D1',d1tr(t0),'rule',rule,'逆TL',opp)
    if x['id'] not in have: LL.append(dict(id=x['id'],v=v,te=te,label=a,set='懸念 12（12/25）'))
json.dump(LL,open(p,'w'),ensure_ascii=False,indent=0)
