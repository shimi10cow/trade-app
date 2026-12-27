"""Match again, allowing the auto line to appear up to DELAY after you drew yours (the auto waits for confirmation), and any TF."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tlval_raw.py').read().split("O=[o for o")[0])
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o['type']=='t' and not o.get('del') and o.get('rt') and o.get('t2') and not o.get('src')]
ALL=[x for x in AU]
for TOL in (0.3,0.5):
  for DL in (0,1,3,7):
    ok=0; sametf=0; late=[]
    for o in O:
        T=o['rt']; a4=A4[J.searchsorted(T,'right')-1]; hit=None
        for nm,tf,r in ALL:
            if r[0]>T+DL*1440 or r[1]<=T: continue
            d=max(abs(val(r[2],r[3],r[4],r[5],o['t1'])-o['p1']),abs(val(r[2],r[3],r[4],r[5],o['t2'])-o['p2']))/a4
            if d<=TOL and (hit is None or r[0]<hit[2][0]): hit=(nm,tf,r)
        if hit: ok+=1; sametf+=hit[1]==o.get('tf'); late.append(max(0,(hit[2][0]-T)/1440))
    print(f'差 {TOL}ATR 以内・遅れ {DL} 日まで：一致 {ok}/{len(O)}（時間足も同じ {sametf}）'+(f'、遅れの中央値 {np.median(late):.1f} 日' if late else ''))
