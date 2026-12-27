"""v6 (12/25): stage 2/3 with the new trend lines (the page's lines from mkdowtl3: ptl/ctl_EURUSD.json). Area = fort, return move of the
previous high, and the propulsion TLs of the chosen TFs on show at t (not broken). Correction filter as v5 with the page's correction TLs.
Value of a line at t: straight in bars (trading time), like the chart. argv: TFs for the area, e.g. H4 or D1,H4 or D1,H4,H1"""
import sys
AREA=(sys.argv[1] if len(sys.argv)>1 else 'H4').split(',')
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v4.py').read().split("\nyrs=sum(")[0].replace('MODE=sys.argv[1] if len(sys.argv)>1 else "last2"','MODE="last2"'))
PT=json.load(open(__import__('os').environ.get('PTF',f'{SP}/review/data/ptl_EURUSD.json'))); CT=json.load(open(__import__('os').environ.get('CTF',f'{SP}/review/data/ctl_EURUSD.json')))
def lv_at(r,t):
    a,b,k=HJ.searchsorted(r[2],'right')-1,HJ.searchsorted(r[4],'right')-1,HJ.searchsorted(t,'right')-1
    return r[3]+(r[5]-r[3])*(k-a)/max(1,b-a) if b>a else r[5]
def base(v,t):
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440]
    L=[]; lows=[r for r in P if r[1]==-v]
    if lows: L.append((lows[-1][3],'砦'))
    j=HJ.searchsorted(t,'right')-1
    for r in P:
        if r[1]==v:
            k0=HJ.searchsorted(r[4])
            if k0<j and (v*(Hc[k0:j+1]-r[3])>0).any(): L.append((r[3],'前の高値'))
    for tf in AREA:
        for r in PT[tf]:
            if r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t): L.append((lv_at(r,t),'推進TL'))
    return L
_lv=base
BACK={'H4':5*1440,'H1':2*1440}
REC=int(__import__('os').environ.get('REC','0'))   # 1 = only the correction TL of this pullback (1st point within BACK before the touch)
def ct_ok(v,t,tf,t0=None): return not any(r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t) and (not REC or t0 is None or r[2]>=t0-BACK[tf]) for r in CT[tf])
yrs=sum((b-a)/525600 for _,a,b in WIN)
for src,vf in (('あなたの目線',lambda n,t:uview(t)),('目線 v1',lambda n,t:at(V1[n],t))):
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(vf,name,a,b)
    ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
    for rule,keep in (('調整TL なし',lambda e:True),('調整TL H4',lambda e:ct_ok(e['v'],e['te'],'H4',e['t0'])),('調整TL H4・H1',lambda e:ct_ok(e['v'],e['te'],'H4',e['t0']) and ct_ok(e['v'],e['te'],'H1',e['t0']))):
        K=[e for e in ent if keep(e)]
        got=[o for o in M if any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for e in K)]
        print(f"エリアの線 {'+'.join(AREA)} | {src} {rule}: 候補 {len(K)/yrs:.0f}/年、印 {len(got)}/{len(M)}")
