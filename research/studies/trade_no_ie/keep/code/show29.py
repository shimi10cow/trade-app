import json,itertools
G=json.load(open('g29/raw.json'))
for k,g in itertools.groupby(G,key=lambda r:r['seg']):
    print('##',k); last=None
    for r in g:
        x=(r['date'][:13],r['bal'],r['cnt'],r['n'],str([y[:5] for y in r['rows']][-2:]))
        if (x[2],x[3],x[4])!=last: print('  ',r['t'],*x)
        last=(x[2],x[3],x[4])
