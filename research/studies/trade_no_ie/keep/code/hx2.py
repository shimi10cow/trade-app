exec(open('hx.py').read().split("o=[]\nG=")[0].replace("; o=[]",""))
G=[('Asia/Tokyo',np.arange(420,5800,30)),('America/New_York',np.arange(-480,4400,30))]; W={k:P_(k,m) for k,m in G}; o=[]
for e,em in G:
    for i,a in enumerate(em):
        if (e=='Asia/Tokyo' and not 420<=a<=960) or (e!='Asia/Tokyo' and not -480<=a<=600): continue
        for x,xm in G:
            D=s[:,None]*(W[x]-W[e][:,[i]]); 
            for j in range(len(xm)):
                v=D[:,j]
                if v.std()==0: continue
                k=np.median(y[np.abs(v)>60]/v[np.abs(v)>60]) if (np.abs(v)>60).sum()>8 else 1; o.append((round(float(np.median(abs(v-y))),1),round(float(np.corrcoef(v,y)[0,1]),3),int((abs(v-y)<15).sum()),round(float(k),2),e[-5:],a/60,x[-5:],xm[j]/60))
o.sort(); print('誤差の中央値が小さい順',*o[:5],sep='\n '); o.sort(key=lambda t:-t[1]); print('相関が高い順',*o[:5],sep='\n '); o.sort(key=lambda t:-t[2]); print('一致数',*o[:5],sep='\n ')
