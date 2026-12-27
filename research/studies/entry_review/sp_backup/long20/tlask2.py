"""12/25 check list: your H4 / H1 lines no auto line matched at their break (Dow-point lines). Shows your line, the nearest auto line of the
same TF on show then, and that TF's Dow points, to see whether the Dow missing your point is the reason. Lines you already commented on are left out."""
import sys,os; os.environ['SNAP']='1'
SPX='/tmp/claude-0/s/784052288241/scratchpad'; sys.argv=['x',f'{SPX}/dsr_ptl.json',f'{SPX}/dsr_ctl.json']
exec(open(f'{SPX}/long20/tleval5.py').read())
f=lambda t:__import__('datetime').datetime.fromtimestamp(t*60,__import__('datetime').UTC).strftime('%m-%d %H:%M')
fy=lambda t:__import__('datetime').datetime.fromtimestamp(t*60,__import__('datetime').UTC).strftime('%Y-%m-%d %H:%M')
PV={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['piv'] for tf in ('H1','H4')}; BAR={'H1':60,'H4':240}
KIND={}
for nm in ('ptl','ctl'):
    for tf,R in json.load(open(f'{SPX}/dsr_{nm}.json')).items():
        for r in R: KIND[(tf,r[2],r[4],r[0])]=nm
Jc=json.load(open(f'{SP}/review/data/check_EURUSD.json')); done={x['ln']['uid'] for x in Jc.get('look',[]) if x['id'].startswith('EURUSD-U')}
L=[]
for o,T in MISS:
    if o['tf']=='D1' or o['id'] in done: continue
    tf=o['tf']; JT=FR[tf][0]; g=lambda t:JT.searchsorted(t,'right')-1; a4=A4[J.searchsorted(T,'right')-1]
    def vv(r,t): a,b=g(r[2]),g(r[4]); return r[3]+(r[5]-r[3])*(g(t)-a)/max(1,b-a) if b>a else 1e9
    isd=lambda t,p:any(abs(r[2]-t)<=BAR[tf] and abs(r[3]-p)<=0.0003 for r in PV[tf])
    d1,d2=isd(o['t1'],o['p1']),isd(o['t2'],o['p2'])
    cand=[r for t2,r in AU if t2==tf and r[0]<=T<=r[1]+1]
    best=min(cand,key=lambda r:max(abs(vv(r,o['t1'])-o['p1']),abs(vv(r,o['t2'])-o['p2']))) if cand else None
    dw=lambda ok:'ダウの点' if ok else '【ダウの点ではない】'
    q=(f"あなたの {tf} の線（1 点目 {f(o['t1'])}＝{dw(d1)}、2 点目 {f(o['t2'])}＝{dw(d2)}）が割れた時です。丸は {tf} のダウの高値・安値（自動）。"
       +("紫の太線は、その時に出ていた同じ時間足の自動の線で一番近いもの。" if best else "この時、同じ時間足の自動の線は出ていませんでした。")
       +"外れた理由を一言（ダウが点を取っていない・点の時間足が違う・自動の線が違う・自動の方が正しい）")
    if best:
        nm=KIND.get((tf,best[2],best[4],best[0]),'ptl')
        ln=dict(ta=best[2],pa=best[3],tb=best[4],pb=best[5],t0=best[0],t1=best[1],br=best[7],pk=('c:' if nm=='ctl' else '')+f"{tf}:{best[2]}:{best[4]}",uid=o['id'],tf=tf,dow=1)
    else: ln=dict(ta=o['t1'],pa=o['p1'],tb=o['t2'],pb=o['p2'],t0=o['t1'],t1=o['t1'],br=0,pk='-',uid=o['id'],tf=tf,dow=1)
    L.append(dict(id=f"EURUSD-V{o['id']}",t=int(T),s=1 if o['p2']>o['p1'] else -1,kind=f"線が外れた理由（あなたの {tf}）",q=q,text=q,items=[],ln=ln,
                  note=f"{'両方ダウ' if d1 and d2 else 'ダウにない点あり'}"))
    print(tf,fy(o['t1']),'→',fy(o['t2']),'割れ',fy(T),'ダウ',d1,d2,'自動あり' if best else '自動なし')
Jc['look']=L; json.dump(Jc,open(f'{SP}/review/data/check_EURUSD.json','w'),ensure_ascii=False); print(len(L),'件')
