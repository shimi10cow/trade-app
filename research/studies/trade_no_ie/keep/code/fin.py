import json,re,collections,csv,datetime as dt
L=json.load(open('work/led.json')); R={r['i']:r for r in json.load(open('work/raw.json'))}
fix={(1,20,5):('pair','EUR/AUD'),(9,10,2):('pair','EUR/AUD'),(1,20,6):('lot',2.04),(2,5,3):('lot',.75),(3,23,3):('lot',.84),(5,13,0):('lot',.48),(5,15,3):('lot',.41),(5,28,0):('lot',1.33),(6,16,3):('lot',2.83),(7,29,4):('lot',1.03),(8,20,2):('lot',.75),(8,28,0):('lot',3.47),(9,21,0):('lot',3.57),(10,12,0):('lot',3.77),(11,20,9):('lot',.57),(11,23,6):('lot',1.75),(11,23,8):('lot',.29),(11,23,9):('lot',.57),(11,23,10):('lot',.87),(11,24,1):('lot',.63),(11,24,4):('lot',.91),(11,25,1):('lot',2.06),(11,26,3):('lot',1.57),(11,26,4):('lot',1.88),(11,30,0):('lot',2.11),(11,30,3):('lot',.67),(12,2,1):('lot',.52),(12,4,0):('lot',.81),(12,10,0):('lot',2.11),(12,11,6):('lot',.54),(12,15,1):('lot',.82),(12,15,2):('lot',1.64),(12,15,4):('lot',.98),(12,16,2):('lot',1.97),(12,18,6):('lot',1.93),(12,22,1):('lot',1.68),(12,22,2):('lot',2.01),(12,23,2):('lot',2.01),(12,24,2):('lot',2.0),(1,22,0):('lot',.66)}
plfix={(3,31,6):15445,(11,26,4):17348,(11,30,3):34041,(12,23,0):10744,(12,23,2):-19150}
rows=[];n=0;chk=[]
for a,o in enumerate(L):
    m,d=o['d']; o['start']={(11,27):6705273}.get((m,d),o['start'])
    for j,t in enumerate(o['T']):
        n+=1; f=fix.get((m,d,j)); t=list(t)
        if f: t[0 if f[0]=='pair' else 2]=f[1]
        src=o['src'][j]
        if (m,d,j) in plfix: t[3]=plfix[m,d,j]
        rows.append(dict(no=n,date=f'2026-{m:02d}-{d:02d}',pair=t[0],dir={'S':'sell','B':'buy'}[t[1]],lot=t[2],pl=t[3],pl_source=src,seq=j+1,day_start_balance=o['start']))
    MK={(3,16):('AUD/USD','sell'),(6,25):('USD/JPY','sell'),(7,24):('AUD/USD','sell'),(8,31):('EUR/GBP','sell')}
    for u in range(o['unseen']):
        n+=1; rows.append(dict(no=n,date=f'2026-{m:02d}-{d:02d}~',pair=MK.get((m,d),('',''))[0],dir=MK.get((m,d),('',''))[1],lot='',pl=o['diff'],pl_source='unseen_between_frames',seq='',day_start_balance=o['start']))
    s=sum(r['pl'] or 0 for r in rows if r['date'][:10]==f'2026-{m:02d}-{d:02d}')
    if a+1<len(L):
        nx={(11,27):6705273}.get(tuple(L[a+1]['d']),L[a+1]['start'])
        if abs(o['start']+s-nx)>1: print('MISMATCH',m,d,o['start'],s,nx)
# independent check vs tesseract
votes=collections.Counter(int(re.sub(r'\D','',x['pl'])) for r in R.values() for x in r['rows'] if re.sub(r'\D','',x['pl']))
nv=[r for r in rows if r['pl'] and r['pl_source']=='screen' and votes[abs(r['pl'])]==0]
print('no tesseract agreement:',len(nv),[(r['date'],r['pair'],r['pl']) for r in nv])
known=[r for r in rows if r['pl'] is not None]
print(n,'win',sum(r['pl']>0 for r in known),'loss',sum(r['pl']<=0 for r in known),collections.Counter(r['pl_source'] for r in rows), 'sum',sum(r['pl'] for r in known)+3099795)
print('none',[r for r in rows if r['lot'] is None or r['pl'] is None])
w=csv.DictWriter(open('work/trades.csv','w'),rows[0].keys());w.writeheader();w.writerows(rows)
