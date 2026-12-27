import json,sys,subprocess
for fn in sys.argv[1:]:
    K=json.load(open(fn)); m=[e['mfe'] for e in K]; r=lambda x:sum(v>=x for v in m)/len(m)
    g=subprocess.run(['python3','regress.py',fn],capture_output=True,text=True,env={'W':'240','PATH':'/usr/bin:/bin'}).stdout.strip().splitlines()[0]
    print(f"{fn:22s} {len(K):3d}件 2R {r(2):.0%} 3R {r(3):.0%} 5R {r(5):.0%} | {g}")
