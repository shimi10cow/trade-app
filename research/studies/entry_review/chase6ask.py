exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/chase6.py').read().split("if __name__")[0])
L=[]; cnt={}
for o in sorted(M,key=lambda o:o['t1']):
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    I=info(v,t,t-8*60,a4); k=I['脚']
    if cnt.get(k,0)>=3: continue
    cnt[k]=cnt.get(k,0)+1
    lg='、'.join(f(x)[3:11] for x in I['T'][-3:])
    q=(f"あなたの印（{'買い' if v>0 else '売り'}）。自動の読み（数え直し）：波の始まり {f(I['tw'])}、M15 の脚の始まり（きっかけ／切り下げを否定した所） {lg or 'なし'}。"
       f"→ この印は「{k}」" + (f"、その脚の始まりから {I['遅れ']:.1f} 時間後" if k!='まだ転換前' else '') +
       "。合ってる？ 同じエントリー／別エントリーの見方が違えば教えてください")
    L.append(dict(id=f"EURUSD-L{int(t)}",t=int(t),s=v,kind='M15 の脚の数え方の確認',q=q,text=q,items=[[k,True]]))
P=f'{SP}/review/data/check_EURUSD.json'; J=json.load(open(P)); J['look']=L+[x for x in J['look'] if not x['id'].startswith('EURUSD-L')]; json.dump(J,open(P,'w'),ensure_ascii=False)
print(len(L),cnt,len(J['look']))
