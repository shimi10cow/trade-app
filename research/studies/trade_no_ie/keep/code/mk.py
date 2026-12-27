t=open('tpl.html').read().replace('/*DATA*/',open('rep.json').read()); open('/home/user/fx_trade_analysis/ea_report.html','w').write(t); print(len(t))
