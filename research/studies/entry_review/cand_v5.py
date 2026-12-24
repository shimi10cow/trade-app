"""v5 = v3 + correction filter with the page's auto correction TLs (ctl_EURUSD.json after tfassign): no entry while a correction TL of
H4 (and H1) in the trade direction is shown and not yet broken. Propulsion TL levels from the page's auto H4 lines (ptl after tfassign)."""
import sys
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v4.py').read().split("\nyrs=sum(")[0].replace('MODE=sys.argv[1] if len(sys.argv)>1 else "last2"','MODE="last2"'))
CT=json.load(open(f'{SP}/review/data/ctl_EURUSD.json'))
def ct_ok(v,t,tf): return not any(r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t) for r in CT[tf])
yrs=sum((b-a)/525600 for _,a,b in WIN)
for src,vf in (('あなたの目線',lambda n,t:uview(t)),('目線 v1',lambda n,t:at(V1[n],t))):
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(vf,name,a,b)
    ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
    for rule,keep in (('v3',lambda e:True),('v4（前の調整TL）',lambda e:corr_ok(e['v'],e['te'],'H4') and corr_ok(e['v'],e['te'],'H1')),
                      ('v5 H4',lambda e:ct_ok(e['v'],e['te'],'H4')),('v5 H4・H1',lambda e:ct_ok(e['v'],e['te'],'H4') and ct_ok(e['v'],e['te'],'H1'))):
        K=[e for e in ent if keep(e)]
        got=[o for o in M if any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for e in K)]
        print(f"{src} {rule}: 候補 {len(K)/yrs:.0f}/年、印 {len(got)}/{len(M)}")
