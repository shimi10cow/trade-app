# P/L ratio check: EURUSD vs USDCHF raw images rows for suspicious days
import pickle; A=pickle.load(open('w25/lab2.pkl','rb')); M=A[A.strategy=='M']; print([c for c in A.columns]); print(M[M.columns[:16]].to_string())
