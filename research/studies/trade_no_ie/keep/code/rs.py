import pandas as pd
d=pd.read_pickle('w25/final.pkl'); b=d[(d['時刻照合']=='不一致')]; print(b[b.strategy.isin('B G1 H L N2 D A A2 E G3 G4 G5 J K2 C'.split())][['date','pair','dir','lot','pips','照合差','strategy']].sort_values(['strategy','date']).round(1).to_string())
