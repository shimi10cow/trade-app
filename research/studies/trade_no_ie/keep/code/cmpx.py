# per-trade residual: XM vs OANDA, same trades
import pandas as pd,numpy as np,subprocess,sys,pickle
S='/tmp/claude-0/s/252271532837/scratchpad/'
o={}
for k,d in(('OANDA',''),('XM','xmw/')):
    src=open(S+d+'final.py').read().replace("A['時刻照合']=A.apply","A.to_pickle('/tmp/claude-0/s/252271532837/scratchpad/cx_%s.pkl');raise SystemExit\nA['時刻照合']=A.apply"%k)
    open(S+d+'cx_tmp.py','w').write(src); subprocess.run([sys.executable,'cx_tmp.py'],cwd=S+d,capture_output=True); o[k]=pd.read_pickle(S+f'cx_{k}.pkl')
a,b=o['OANDA'],o['XM']; assert (a.no.values==b.no.values).all() and len(a)==len(b)
ok=a['照合差'].notna()&b['照合差'].notna()&(a.strategy==b.strategy)&(a.pair!='NASDAQ100'); print('共通',ok.sum())
for k,x in o.items():
    x=x[ok].copy(); x['r_']=x['照合差']-x.groupby('pair')['照合差'].transform('median'); o[k]=x
    e=x.r_.abs(); print(k,'誤差 中央',round(e.median(),3),'平均(上限10)',round(e.clip(upper=10).mean(),3),'≤0.5p',round((e<=.5).mean(),3),'≤1p',round((e<=1).mean(),3),'≤3p',round((e<=3).mean(),3))
ea,eb=o['OANDA'].r_.abs(),o['XM'].r_.abs(); print('XMの方が近い',int((eb<ea).sum()),'OANDAの方が近い',int((ea<eb).sum()))
print(pd.DataFrame({'OANDA':ea.groupby(o['XM'].pair).median(),'XM':eb.groupby(o['XM'].pair).median()}).round(2).T.to_string()); print(pd.DataFrame({'OANDA':ea.groupby(o['XM'].strategy).median(),'XM':eb.groupby(o['XM'].strategy).median()}).round(2).T.to_string())
print('スプレッド相当(照合差の中央値)',o['XM'].groupby('pair')['照合差'].median().round(2).to_dict())
