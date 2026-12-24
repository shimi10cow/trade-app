"""13-4: drop late entries (chasing). Entry distance from the pullback extreme, in ATR4; and whether the entry comes after the M15 already ran."""
import sys; sys.argv=['x','rm','1.0']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v2.py').read().split("VF={")[0])
for src,vf in (('あなたの目線',lambda n,t:uview(t)),('目線 v1',lambda n,t:at(V1[n],t))):
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(vf,name,a,b)
    ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
    for e in ent:
        v=e['v']; i0=MJ.searchsorted(e['t0']-4*60); i1=MJ.searchsorted(e['te'],'right')
        x=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max()); e['off']=v*(Mc[i1-1]-x)/e['a4']
    yrs=sum((b-a)/525600 for _,a,b in WIN)
    for lim in (9,1.5,1.0,0.8,0.6):
        k=[e for e in ent if e['off']<=lim]
        got=sum(any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for e in k) for o in M)
        print(f"{src} 底から {lim if lim<9 else '制限なし'} ATR4 以内: 候補 {len(k)/yrs:.0f}/年、印 {got}")
