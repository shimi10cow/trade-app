# M and H with XM M1 (run in xmw2)
import io,contextlib,sys
src=open('mt.py').read()
src=src.replace("d<dt.date(2026,12,10)","d<dt.date(2026,12,24)"); exec(src)
