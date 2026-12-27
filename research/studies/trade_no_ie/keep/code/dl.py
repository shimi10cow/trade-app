import urllib.request,calendar,sys,os
from concurrent.futures import ThreadPoolExecutor
P={'NAS100USD':'US-Nas-100','USDJPY':'USDJPY','EURUSD':'EURUSD','GBPUSD':'GBPUSD','AUDUSD':'AUDUSD','USDCHF':'USDCHF','EURJPY':'EURJPY','GBPJPY':'GBPJPY','EURGBP':'EURGBP','EURAUD':'EURAUD'}
J=[]
for p,n in P.items():
    repo=f'OANDA_{p}_{n}'
    for y,m in [(2024,11),(2024,12)]+[(y,m) for y in(2025,2026) for m in range(1,13)]:
        l=calendar.monthrange(y,m)[1]; J.append((p,f'https://huggingface.co/datasets/bunqi/{repo}/resolve/main/1/{repo}_1_{y}-{m:02d}-01_to_{y}-{m:02d}-{l}.parquet',f'oa/{p}_{y}_{m:02d}.parquet'))
def g(j):
    if os.path.exists(j[2]): return j[0],'ok'
    for k in range(3):
        try:
            d=urllib.request.urlopen(j[1],timeout=40).read(); open(j[2],'wb').write(d); return j[0],'ok'
        except urllib.error.HTTPError as e:
            if e.code!=429 and e.code<500: return j[0],e.code
        except Exception as e: err=str(e)
        import time; time.sleep(2*(k+1))
    return j[0],'fail'
import collections
with ThreadPoolExecutor(12) as ex: r=list(ex.map(g,J))
print(collections.Counter(r))
