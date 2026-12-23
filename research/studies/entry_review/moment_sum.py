import json,glob,pandas as pd,numpy as np
R=pd.concat([pd.DataFrame(json.load(open(f))).assign(win=f[-8:-5]) for f in sorted(glob.glob('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/moment_W*.json'))])
for c in R.columns:
    if R[c].dtype==object and set(R[c].dropna().unique())<= {'True','False',True,False}: R[c]=R[c].map(lambda x: x in(True,'True'))
def table(D,title):
    Mk=D[D.mark==1]; Nb=D[D.mark==0]
    print(f'===== {title}（▲▼ {len(Mk)}、まわりの足 {len(Nb)}）')
    for c in ['abc_30','abc_2h','ctl15_30','dow15_30','ctl1_60','h1_pin','h1_engulf','h1_dir','m15_dir','above_ema','user_line']:
        a=Mk[c].mean(); b=Nb[c].mean(); print(f'  {c:10} ▲▼ {a*100:3.0f}%  まわり {b*100:3.0f}%  倍率 {a/b if b else np.nan:.1f}')
    for c in ['off_low','low_age','last4']:
        print(f'  {c:10} ▲▼ 中央 {Mk[c].median():.2f}  まわり 中央 {Nb[c].median():.2f}')
    def hb(x): return pd.cut(x,[-1,7,14,20,24],labels=['0-8','8-15','15-21','21-24'])
    print('  時間帯 ▲▼',hb(Mk.hour).value_counts(normalize=True).sort_index().round(2).to_dict(),' まわり',hb(Nb.hour).value_counts(normalize=True).sort_index().round(2).to_dict())
table(R,'全部')
table(R[R.tf!='H4'],'M15・H1 の ▲▼ だけ')
# combined trigger: any of the 3 old triggers vs abc, and off_low small
D=R[R.tf!='H4']; Mk=D[D.mark==1]; Nb=D[D.mark==0]
print('\n組み合わせ（M15・H1 の ▲▼）')
for n,f in (('今のきっかけ（どれか 30 分）',lambda X:X.ctl15_30|X.dow15_30|X.ctl1_60),
            ('今のきっかけ かつ 押しの先から 1ATR4 以内',lambda X:(X.ctl15_30|X.dow15_30|X.ctl1_60)&(X.off_low<=1.0)),
            ('今のきっかけ かつ 押しの先から 0.6ATR4 以内',lambda X:(X.ctl15_30|X.dow15_30|X.ctl1_60)&(X.off_low<=0.6)),
            ('今のきっかけ かつ H1 足が入る向き',lambda X:(X.ctl15_30|X.dow15_30|X.ctl1_60)&X.h1_dir),
            ('今のきっかけ かつ 自分の線',lambda X:(X.ctl15_30|X.dow15_30|X.ctl1_60)&X.user_line),
            ('今のきっかけ かつ 15〜24 時',lambda X:(X.ctl15_30|X.dow15_30|X.ctl1_60)&(X.hour>=15))):
    a=f(Mk).mean(); b=f(Nb).mean(); print(f'  {n}: ▲▼ {a*100:.0f}%  まわり {b*100:.1f}%  倍率 {a/b:.1f}（▲▼ 1 つにつき、まわりの 4 日でこれが出る足 {f(Nb).sum()/len(Mk):.0f} 本）')
