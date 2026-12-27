"""Check list: your H4 / D1 replay lines that no auto line matched at their break; your line + the nearest auto line on show then."""
import sys; sys.argv=['x',f'/tmp/claude-0/s/784052288241/scratchpad/review/data/ptl_EURUSD.json','/tmp/claude-0/s/784052288241/scratchpad/review/data/ctl_EURUSD.json']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tleval4.py').read())
f=lambda t:__import__('datetime').datetime.fromtimestamp(t*60,__import__('datetime').UTC).strftime('%m-%d %H:%M')
KIND={}
for nm in ('ptl','ctl'):
    for tf,R in json.load(open(f'{SP}/review/data/{nm}_EURUSD.json')).items():
        for r in R: KIND[(tf,r[2],r[4],r[0])]=nm
L=[]
for o,T in MISS:
    if o['tf'] not in ('H4','D1'): continue
    a4=A4[J.searchsorted(T,'right')-1]; cand=[(tf,r) for tf,r in AU if r[0]<=T<=r[1]+1]
    best=min(cand,key=lambda x:max(abs(val(x[1][2],x[1][3],x[1][4],x[1][5],o['t1'])-o['p1']),abs(val(x[1][2],x[1][3],x[1][4],x[1][5],o['t2'])-o['p2']))) if cand else None
    tfj='日足' if o['tf']=='D1' else 'H4'
    if best:
        tf,r=best; nm=KIND.get((tf,r[2],r[4],r[0]),'ptl'); kd='調整TL' if nm=='ctl' else '推進TL'
        q=(f"あなたの {tfj} の線（{f(o['t1'])}〜{f(o['t2'])}）が割れた時です。紫の太線が、その時に出ていた自動の線の中で一番近い線（{'日足' if tf=='D1' else tf} {kd}）。"
           "何が違うか一言（例：点が違う・時間足が違う・この線は自動に出ていない・自動の方が正しい）")
        ln=dict(ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=r[1],br=r[7],pk=('c:' if nm=='ctl' else '')+f"{tf}:{r[2]}:{r[4]}",uid=o['id'])
        kind=f"線の違い（あなたの {tfj}）"
    else:
        q=f"あなたの {tfj} の線（{f(o['t1'])}〜{f(o['t2'])}）が割れた時です。この時、自動の線は 1 本も出ていませんでした。この線はどう引いた？（どの山谷を結んだか一言）"
        ln=dict(ta=o['t1'],pa=o['p1'],tb=o['t2'],pb=o['p2'],t0=o['t1'],t1=o['t1'],br=0,pk='-',uid=o['id']); kind=f"線の違い（あなたの {tfj}）"
    s=1 if o['p2']>o['p1'] else -1
    L.append(dict(id=f"EURUSD-U{o['id']}",t=int(T),s=s,kind=kind,q=q,text=q,items=[],ln=ln))
Pf=f'{SP}/review/data/check_EURUSD.json'; Jc=json.load(open(Pf)); Jc['look']=L; json.dump(Jc,open(Pf,'w'),ensure_ascii=False); print(len(L),'件')
