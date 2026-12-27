import pandas as pd,glob,sys
X=sys.path[0]+'/xm/'
L=lambda n,tf:pd.concat([pd.read_csv(f,parse_dates=['time']) for f in sorted(glob.glob(f'{X}{n}_{tf}_*'))]).set_index('time')
