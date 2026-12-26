exec(open('az.py').read().split("print('年数'")[0])
def row(nm,F,base):
    L=[e for e in base if F(e)]
    out=[]
    for k in (2,3,5): out.append(f"{k}R A {s([e for e in L if e['half']=='A'],k)} B {s([e for e in L if e['half']=='B'],k)}")
    print(f"{nm:34s} {len(L)/yrs:4.0f}/年 | "+' | '.join(out))
S=[e for e in K if std(e)]
row('今の標準',lambda e:True,S)
row('標準−H1推進TLだけ',lambda e:not e['h1only'],S)
row('標準−H1推進TLだけ−CTR外す',lambda e:not e['h1only'],[e for e in K if not any(f(e) for n,f in STD.items() if n!='CTR')])
row('標準＋H1ダウ逆だけ',lambda e:e['h1']==-1,S)
row('標準−H1だけ＋H1ダウ逆',lambda e:e['h1']==-1 and not e['h1only'],S)
row('ゆるい＋H1ダウ逆',lambda e:e['h1']==-1,K)
row('ゆるい＋H1ダウ逆−H1だけ',lambda e:e['h1']==-1 and not e['h1only'],K)
print('でたらめ 2R 33% 3R 25% 5R 17%')
