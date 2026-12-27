import csv,time
s=open('reada.py').read(); s=s[:s.index("\nif __name__=='__main__':")]; exec(s)
B='d29/FX_all_29_gaps/'; MF=list(csv.DictReader(open(B+'frame_manifest.csv',encoding='utf-8-sig')))
FN=lambda i:B+MF[i-5000]['full_screen_path']
if __name__=='__main__':
    t0=time.time()
    with Pool(4) as p: G=p.map(rd,range(5000,5000+len(MF)),chunksize=6)
    for r in G: r.update(seg=MF[r['i']-5000]['date'],t=float(MF[r['i']-5000]['frame_time_s']))
    json.dump(G,open('g29/raw.json','w'),ensure_ascii=False); print(len(G),time.time()-t0)
