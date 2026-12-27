import json,re
R=json.load(open('work/raw.json'))
P=['USD/JPY','EUR/USD','GBP/USD','AUD/USD','USD/CHF','EUR/GBP','EUR/JPY','GBP/JPY','USD/CAD','NZD/USD','AUD/JPY']
import difflib
def pair(s):
    m=difflib.get_close_matches(s,P,1,0.6); return m[0] if m else '?'+s
out=[]
for r in R:
    m=re.search(r'(\d+)月(\d+)日',r['date'])
    c=re.search(r'(\d+)\s*/\s*6',r['cnt'])
    e=dict(i=r['i'],d=(int(m[1]),int(m[2])) if m else None,cnt=int(c[1]) if c else None,bal=int(re.sub(r'\D','',r['bal']) or 0),pair=pair(r['pair']),rawdate=r['date'],n=r['n'])
    s=re.sub(r'\D','',r['day']); e['day']=(int(s) if s else None); e['dsg']=-1 if r['dred']>100 else 1 if r['dblue']>100 else 0
    e['rows']=[]
    for x in r['rows']:
        b,g,rr=x['bg']; col='L' if rr>b+3 and rr>40 else 'W' if b>58 else 'O'
        lot=re.sub(r'\D','',x['lot'])[:3]
        dr='S' if '売' in x['dir'] else 'B' if '買' in x['dir'] else '?'+x['dir']
        pl=re.sub(r'\D','',x['pl'])
        e['rows'].append([pair(x['pair']),dr,int(lot)/100 if len(lot)==3 else None,col,(int(pl)*(1 if col=='W' else -1) if pl and col!='O' else None)])
    out.append(e)
json.dump(out,open('work/parsed.json','w'),ensure_ascii=False)
if __name__=='__main__':
    for e in out: print(e['i'],e['d'],e['cnt'],e['bal'],(e['day'] or 0)*e['dsg'],e['pair'],e['n'],' | '.join(' '.join(map(str,x)) for x in e['rows']))
