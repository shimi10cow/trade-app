import sys,json,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/y2010.py').read().split("g=lambda t:")[0])
C=json.load(open(f'{SP}/long20/cand2010_p1.0.json'))
exec(open(f'{SP}/long20/push2010.py').read().split('marks=sorted')[0].split('exec(open')[0]) if False else None
marks=[o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1]
hit=lambda t,s: any(abs(o['t1']-t)<=12*60 and (1 if o['type']=='pb' else -1)==s for o in marks)
J0=json.load(open(f'{SP}/review/data/check_EURUSD.json')); J0['look']=[x for x in J0['look'] if x['t']<A0]; have={x['id'] for x in J0['look']}
new=[]
for s,t,na,nu in C:
    if hit(t,s): continue
    t0=t-15; it=[['目線と同じ向き',True],['H4 ダウ同じ向き',trend('H4',t)==s],['日足ダウ同じ向き',trend('D1',t)==s],['H1 ダウ同じ向き',trend('H1',t)==s],
        ['自分の帯・線の近く',bool(nu)],['自動の推進TLの近く',bool(na)],['M15 調整TLブレイク/ダウ転換・H1 調整TLブレイク(30分)',True],['押しが入った後(1ATR 以上伸びてから)',True]]
    pl=('自分の'+'・'.join(sorted(set(nu))) if nu else '')+(('、' if nu else '')+'自動の推進TL('+','.join(na)+')' if na else '')
    tx=f"{'買い' if s>0 else '売り'}目線、H4 {'同じ向き' if trend('H4',t)==s else '逆向き'}・日足 {'同じ向き' if trend('D1',t)==s else '逆向き'}、{pl} の近くで M15 のきっかけ"
    x={'id':f'EURUSD-{int(t0)}','t':int(t0),'s':int(s),'items':it,'text':tx}
    if x['id'] not in have: new.append(x)
print(len(new),'個 追加', sum(1 for x in new if x['items'][4][1]),'個が自分の線の近く')
J0['look']+=new; J0['at']='2026-12-22'; json.dump(J0,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False)
