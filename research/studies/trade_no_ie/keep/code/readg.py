import re
s=open('read25.py').read(); s=s[:s.index("if __name__=='__main__':")]
s=s.replace("cv2.imread(f'd25/trades/Trade_{i:04d}.jpg')","cv2.imread(FN(i))").replace("OFF=27","OFF=0").replace("DT={r['i']","DT0={r['i']"); exec(s)
import glob; DT={}; FN=lambda i:glob.glob(f'd25r/gap*/screenshots/GapFrame_{i-1000:03d}.jpg')[0]
if __name__=='__main__':
    with Pool(4) as p: G=p.map(rd,range(1001,1105),chunksize=4)
    json.dump(G,open('w25g/gap.json','w'),ensure_ascii=False)
    for r in G: print(r['i']-1000,r['date'][:14],r['bal'],r['day'],r['dsg'],r['cnt'],r['win'],r['los'],'n',r['n'],[(x[0],x[1],x[2],x[3],x[4]) for x in r['rows']][-2:], 'BAD' if not(r['cnt'].isdigit() and r['win'] and r['los'] and int(r['cnt'])==int(r['win'])+int(r['los'])) else '')
    print('min',min(x[5] for r in G for x in r['rows']))
