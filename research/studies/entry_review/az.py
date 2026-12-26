import json,glob,datetime,math
y=lambda e:datetime.datetime.fromtimestamp(e['te']*60,datetime.UTC).year
K=[]; [K.extend(json.load(open(f))) for f in sorted(glob.glob('all_*.json'))]
K=[e for e in K if y(e) not in (2008,2015,2020)]
for e in K: e['yr']=y(e); e['half']='A' if e['yr']%2==0 else 'B'; e['dev']=e['yr'] in (2003,2004,2010,2018)
STD=dict(CTR=lambda e:e['h4']==-1 and e['h1']==-1 and e['run4m']>=5, OPP=lambda e:e['opp'], RUNW=lambda e:e['runw']>=9, RUNMAX=lambda e:e['far']>3.5, FX3=lambda e:e['stage']!='初め' and not e['hz'])
std=lambda e:not any(f(e) for f in STD.values())
def s(L,k=2):
    if not L: return '   -   '
    p=sum(e['mfe']>=k for e in L)/len(L); se=math.sqrt(p*(1-p)/len(L)); return f"{len(L):4d}件 {p:4.0%}±{se:.0%}"
yrs=len(set(e['yr'] for e in K))
print('年数',yrs,'全候補',len(K))
print('            ', '全部            ','A（偶数年）      ','B（奇数年）')
for nm,F in (('ゆるい（後の条件なし）',lambda e:True),('今の標準',std)):
    L=[e for e in K if F(e)]; print(f"{nm:14s}", s(L), s([e for e in L if e['half']=='A']), s([e for e in L if e['half']=='B']), f"| {len(L)/yrs:.0f}/年")
print('（2R に届いた割合。でたらめ 33%）')
for k in (3,5):
    L=[e for e in K if std(e)]; print(f"今の標準 {k}R", s(L,k), s([e for e in L if e['half']=='A'],k), s([e for e in L if e['half']=='B'],k), '（でたらめ',f"{1/(k+1):.0%}）")
print('\n◆ 今の標準の中で、各条件に当たる所（＝その条件で切る所）と残る所')
B=[e for e in K if std(e)]
NEW=dict(D1RUN6=lambda e:e['d1']==1 and e['d1run']>=6, H1ONLY=lambda e:e['h1only'], D1RNG=lambda e:e['d1flip']>=2 and e['d1flat'], D1逆=lambda e:e['d1']==-1,
  H4逆=lambda e:e['h4']==-1, H1逆=lambda e:e['h1']==-1, 押し2以上=lambda e:e['npull']>=2, H4進み6以上=lambda e:e['runw']>=6, 遠い2以上=lambda e:e['far']>=2, DB=lambda e:'ダブル' in e['trig'], TL抜けなし=lambda e:'TL抜け' not in e['trig'], 水平線なし=lambda e:not e['hz'])
for nm,F in NEW.items():
    hit=[e for e in B if F(e)]; rest=[e for e in B if not F(e)]
    print(f"  {nm:10s} 当たる A {s([e for e in hit if e['half']=='A'])} B {s([e for e in hit if e['half']=='B'])} | 残る A {s([e for e in rest if e['half']=='A'])} B {s([e for e in rest if e['half']=='B'])}")
print('\n◆ ゆるい中で、今の標準の各条件に当たる所')
for nm,F in STD.items():
    hit=[e for e in K if F(e)]
    print(f"  {nm:10s} 当たる A {s([e for e in hit if e['half']=='A'])} B {s([e for e in hit if e['half']=='B'])}")
print('\n◆ 年ごと（今の標準）')
for yy in sorted(set(e['yr'] for e in B)): L=[e for e in B if e['yr']==yy]; print(' ',yy,s(L),'開発' if L[0]['dev'] else '')
