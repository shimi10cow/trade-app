"""Break the lot calculation on purpose: no order larger than the setting may ever go out.  python -m mt5_ea.clock.tests.test_lots"""
import sys,os,tempfile,logging,collections; logging.disable(50)
import pandas as pd, inspect
from mt5_ea.clock import clock as M, rules as R
from mt5_ea.clock.tests import test_clock as TC
from mt5_ea.live.broker import MT5Broker
src=inspect.getsource(TC.test_mt5); i=src.index("    now = pd.Timestamp"); j=src.index("    m = F()"); ns=dict(pd=pd)
from types import SimpleNamespace as NS
from mt5_ea.live.tests.test_order_guard import FakeMT5
ns.update(NS=NS,FakeMT5=FakeMT5); import textwrap; exec(textwrap.dedent(src[i:j]),ns); F,now=ns['F'],ns['now']
YEN=dict(USD=161.9,CHF=187.8,GBP=207.2,AUD=105.5,JPY=1.)
def run(fault,eq=1_000_000):
    out=collections.Counter(); worst=(0,'')
    for ea,s in M.KEYS:
        m=F(); m.acc.equity=m.acc.balance=eq; m.acc.margin_free=eq; fault(m)
        b=MT5Broker.__new__(MT5Broker); b.mt5=m; b.deviation=20; b._names={}; b.path=''
        cfg=dict(running=True,clock=dict(eas={k:dict(mode='auto',lev=v,syms={x:True for x in R.EAS[k]}) for k,v in M.LEV.items()})); notes=[]
        h=M.Clock(b,lambda:cfg,tempfile.mkdtemp()+'/s.json','demo',lambda k,t:notes.append(t),None)
        h.try_enter(R.Order(ea,s,1,now,now+pd.Timedelta(hours=2),now.date()),now)
        if not m.pos: out['止まった']+=1; continue
        p=m.pos[0]; cs=1 if s=='US100' else 1e5; q='USD' if s=='US100' else s[3:]; real=p.volume*cs*p.price_open*YEN[q]/eq; k=real/(M.LEV[ea]*M.FACTOR.get((ea,s),1))
        out['正しい' if k<=1.03 else '大きすぎて通過']+=1; worst=max(worst,(round(k,1),f'{ea}@{s}'))
    return dict(out),worst
def calc(k,only=None):
    def f(m):
        o=m.order_calc_profit; m.order_calc_profit=lambda t,n,v,a,b:(None if o(t,n,v,a,b) is None else o(t,n,v,a,b)/(k if only is None or n.startswith(only) else 1))
    return f
def noquote(m):
    for c in('CHF','GBP','AUD'): m.ticks.pop(c+'JPY#',None); m.ticks.pop('GBPJPY#' if c=='GBP' else 'x',None) if c!='GBP' else None
def both(*fs): return lambda m:[f(m) for f in fs]
def usd(m): m.profit_in_usd=True; m.order_calc_profit=lambda t,n,v,a,b:(b-a)*(1 if t==0 else -1)*v*m.sym[n].trade_contract_size
def cs(k):
    def f(m):
        for x in m.sym.values(): x.trade_contract_size*=k
    return f
def csonly(m):
    g=m.order_calc_profit; old={n:x.trade_contract_size for n,x in m.sym.items()}
    m.order_calc_profit=lambda t,n,v,a,b:(b-a)*(1 if t==0 else -1)*v*old[n]*m.fx(n)
    for x in m.sym.values(): x.trade_contract_size/=10
def eq10(m): m.acc.equity*=10
def step(m):
    for x in m.sym.values(): x.volume_step=1.; x.volume_min=1.
T={'正常':lambda m:None,'損益計算が1/10':calc(10),'損益計算がドルのまま(前回のゴールドの事故)':usd,'1/10 + 円の相場が取れない':both(calc(10),noquote),'ドルのまま + 相場取れない':both(usd,noquote),'契約サイズだけ1/10':csonly,'損益も契約サイズも1/10':both(csonly,calc(10)),'有効証拠金が10倍に見える':eq10,'最小ロットが1.0':step}
if __name__=='__main__':
    for k,f in T.items():
        o,w=run(f); print(k,o,w); assert not o.get('大きすぎて通過'),k
    assert run(T['正常'])[0]=={'正しい':len(M.KEYS)}
    for e in(100_000,300_000,3_000_000,30_000_000): o,w=run(T['正常'],e); print('資金',e,o,w); assert not o.get('大きすぎて通過')
    from mt5_ea.clock import check_lots
    m=F(); b=MT5Broker.__new__(MT5Broker); b.mt5=m; b._names={}; b.deviation=20; assert check_lots.run(b,{})==0 and not m.pos      # the dry check sends nothing
    calc(10)(m); assert check_lots.run(b,{})>0
    h=M.Clock(b,lambda:c,tempfile.mkdtemp()+'/s.json'); 
    for v in ('5',None,50,-1,0,True,float('nan')):
        c=dict(clock=dict(eas=dict(A=dict(mode='auto',lev=v,syms=dict(USDJPY=True))))); assert h.ea_cfg('A','USDJPY')[0]=='off',v      # an unclear multiple = no trade
    c=dict(clock=dict(eas=dict(A=dict(mode='auto',syms=dict(USDJPY=True))))); assert h.ea_cfg('A','USDJPY')[0]=='off'
    m=F(); j=dict(XAUUSD=('GOLD#',4100.,100,'USD'),XAGUSD=('SILVER#',60.,5000,'USD'),BTCUSD=('BTCUSD#',90000.,1,'USD'),JP225=('JP225Cash#',50000.,1,'JPY'),US500=('US500Cash#',6900.,1,'USD'),US30=('US30Cash#',48000.,1,'USD'),
        AUDJPY=('AUDJPY#',105.5,1e5,'JPY'),CADJPY=('CADJPY#',115.6,1e5,'JPY'),CHFJPY=('CHFJPY#',187.8,1e5,'JPY'),USDCAD=('USDCAD#',1.4,1e5,'CAD'))
    for nm,p,c,q in j.values():
        m.sym[nm]=NS(currency_profit=q,trade_contract_size=c,trade_tick_size=p/1e5,trade_tick_value=1.,volume_min=.01,volume_step=.01,volume_max=50,bid=p,filling_mode=1,digits=5); m.ticks[nm]=NS(bid=p,ask=p,time=0)
    f0=m.fx; m.fx=lambda n:161.9/1.4 if m.sym[n].currency_profit=='CAD' else f0(n)
    b=MT5Broker.__new__(MT5Broker); b.mt5=m; b._names={}; b.deviation=20; assert check_lots.run_technical(b,{})==0 and not m.pos
    print('lots ok')
