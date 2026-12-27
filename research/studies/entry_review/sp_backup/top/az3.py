exec(open('az.py').read().split("print('年数'")[0])
oth=lambda e:not any(f(e) for n,f in STD.items() if n not in ('CTR','FX3'))
fx3=lambda e:not (e['stage']!='初め' and not e['hz'])
def B(days=10,hz=True):
    def F(e):
        if not oth(e): return False
        if e['h4']==1: return fx3(e)
        return e['oppbrk'] is not None and e['oppbrk']<=days and (e['hz'] or not hz) and not e['h1only']
    return F
def row(nm,F,base=K):
    L=[e for e in base if F(e)]
    print(f"{nm:36s} {len(L)/yrs:4.0f}/年 | "+' | '.join(f"{k}R A {s([e for e in L if e['half']=='A'],k)} B {s([e for e in L if e['half']=='B'],k)}" for k in (2,3,5)))
print('年数',yrs)
row('今の標準',std)
row('A：H4 と同じ向きだけ',lambda e:std(e) and e['h4']==1)
for d in (5,10,20): row(f'B：逆は {d}日以内に逆の推進TL割れ＋水平線',B(d))
row('B：逆は 10日以内＋（水平線なくても可）',B(10,False))
row('B の逆の所だけ（10日・水平線）',lambda e:B(10)(e) and e['h4']==-1)
print('でたらめ 2R 33% 3R 25% 5R 17%')
