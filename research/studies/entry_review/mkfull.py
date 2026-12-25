import os
os.environ.update(OPP='1',LH='2',LHRUN='3',CTR='5')
exec(open('mkrand.py').read().split("K=json.load(open('q2_LHRUN=3.json'))")[0])
_S1=DW['H1']['st']; SD=DW['D1']['st']
def tr(tf,t):
    S=DW[tf]['st']; k=SK[tf].searchsorted(t,'right')-1; return S[k][1] if k>=0 else 0
nm=lambda d,v: '同じ向き' if d==v else ('逆' if d==-v else 'なし')
def checklist(e):
    v,t0,te=e['v'],e['t0'],e['te']; a4=A4[HJ.searchsorted(t0,'right')-1]; ie=MJ.searchsorted(te,'right')-1
    h4,h1,d1=tr('H4',t0),tr('H1',t0),tr('D1',t0)
    R=[]
    d=f"H4 ダウ {nm(h4,v)}・H1 ダウ {nm(h1,v)}・日足ダウ {nm(d1,v)}（日足は表示だけで条件には使っていない）"
    if h4==-v: d+=f"。H4 と逆なので『H1 も逆で H4 が 5 ATR 以上進んでいたら入らない』を確認：H4 の進み {_run4(-v,t0):.1f} ATR"
    R.append(('1 方向',d))
    R.append(('2 H4 の位置',f"押し {npull(v,t0)} 回目（{stage(v,t0)}）・起点から {_run4(v,t0):.1f} ATR（9 ATR 以上は入らない。伸び切り＝押し 4 回目以上は H4 調整TL が割れるまで入らない）"))
    R.append(('3 エリア',None))
    cts=[(tf,r) for tf in ('H4','H1') for r in CT[tf] if r[6]==v and r[0]<=te and r[2]>=t0-BACK[tf] and r[7] and r[7]<=te]
    R.append(('4 調整の終わり',('調整TL 割れ：'+'・'.join(sorted(set(tf for tf,_ in cts)))) if cts else 'この押しに H4・H1 の調整TL は引けていない（この条件は素通り）'))
    R.append(('5 きっかけ',f"{e['trig']}（M15 ネックを終値で抜けた所）"))
    i0=MJ.searchsorted(t0-4*60); x_=(Ml if v>0 else Mh)[i0:ie+1]; far=v*(Mc[ie]-(x_.min() if v>0 else x_.max()))/a4
    R.append(('6 入る前の確認',f"根拠がまだ生きている・押しの底から {far:.1f} ATR（3.5 まで）・1 ATR 先に逆向きの H4/日足推進TL なし"))
    return R,cts
def item3(n,e):
    x=item2(n,e); R,cts=checklist(e)
    gr=x['pts'][1]['c'][0]['t']
    for tf,r in cts:
        x['lns'].append(dict(n=len(x['lns'])+1,k='old',lab=f'{tf} 調整TL（割れた）',tf=tf,ta=int(r[2]),pa=float(r[3]),tb=int(r[4]),pb=float(r[5]),t0=int(r[2]),t1=int(e['te']+8*60),br=int(r[7])))
    rows=[dict(k='質問',c=[dict(t=f"【抜き打ち {n}】自動はここで{'買う' if e['v']>0 else '売る'}。下の 1〜6 の条件を全部満たした所。聞きたい事：入る／見送る？ どの条件がおかしい？",s='w')])]
    for k,t in R: rows.append(dict(k=k,c=[dict(t=(t or f'{gr}（触れた線）'),s='g')]))
    x['pts']=rows; x['q']=x['text']=rows[0]['c'][0]['t']; return x
K=json.load(open('std.json'))
lab=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
LT=[(x['v'],x['te']) for x in lab]
U=[e for e in K if not any(v==e['v'] and abs(t-e['te'])<=2*1440 for v,t in LT)]
random.seed(1226); S=sorted(random.sample(U,10),key=lambda e:e['te'])
look=[item3(i+1,e) for i,e in enumerate(S)]
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
print(len(K),len(U))
for x in look[:2]:
    print(x['when']); [print('  ',r['k'],r['c'][0]['t']) for r in x['pts']]
for x in look: print(x['when'],x['pts'][3]['c'][0]['t'],'|',x['pts'][5]['c'][0]['t'][:20])
