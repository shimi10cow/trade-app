import pandas as pd,collections
A=pd.read_pickle('w25/final.pkl'); c=collections.Counter()
for d,g in A.groupby('date'):
    s=list(dict.fromkeys(g.sort_values('seq').strategy))
    for i in range(len(s)):
        for j in range(i+1,len(s)): c[s[i],s[j]]+=1
for a,b in(('A2','F'),('A2','S'),('A2','N2'),('A2','D'),('A2','O'),('L','F'),('L','S'),('L','N2'),('L','D'),('S','F'),('S','N2'),('S','D'),('S','O'),('E','F'),('E','S'),('E','D'),('E','N2'),('D','N2'),('D','F'),('C','O'),('C','F'),('C','S'),('C','M'),('K2','M'),('K2','O'),('K2','C'),('K2','S'),('O','M'),('M','F'),('M','S'),('M','L'),('M','N'),('B','M'),('B','C'),('G5','B'),('G1','G6'),('G5','A2'),('A2','M'),('J','C')): print(a,'→',b,c[a,b],'逆',c[b,a])
