"""1/2 決め（あなた「8 波を足して 10 以上を切る」）：H4 の押し 10 波以上（入りの向きの数え lab.H4.own、ph=押し、n>=10）は入らない。
旗 H4P10CUT=1（旗なしは今まで通り＝切らない）。H4 押し 8 波は EA の単位に足す（レポートの WS に '押し 8波以上' を足す。10 波以上を切った後は 8 波だけになる）。
理由：日足の 10 波以上を切ったのと同じ。押しが 10 回目まで続くのは流れが終わりかけ（今の条件で 22%、136 件、後半 16%）。"""
import os
ON = os.environ.get('H4P10CUT', '0') == '1'
def hit(e):
    o = ((e.get('lab') or {}).get('H4') or {}).get('own') or {}
    return o.get('ph') == '押し' and (o.get('n') or 0) >= 10
def keep(e): return not (ON and hit(e))
