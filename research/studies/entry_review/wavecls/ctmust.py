"""1/2 決め（あなた「A と B を入れていい。理にかなっている」）：転換の確かめがない入りは入らない（旗 CTMUST=1、旗なしは今まで通り＝切らない）。
A：根拠（同じ足・同じ向きの重なりを合わせた触れた線の種類）に 砦・前の高値・出入口 があり、H1 のエントリー前の調整 TL（l3）が割れていない（線が引けない時も含む）→ 入らない。
B：A 以外で、H1 のエントリー前の調整 TL が引けていて割れておらず、H1 の 75 も入りの向きに傾いていない（h1ma の sl < 0：75 の今−5 本前）→ 入らない。
理由：確かめになるのは調整 TL の割れか、H1 の 75 の傾き。砦・前の高値・出入口は触れただけでは止まったと言えないので、調整 TL の割れだけが確かめ。
使い方：ctmust.setup(ALL, MA)（ALL＝重なりを含む全部の入り、MA＝{(通貨, "te,v"): h1ma}）の後、keep(e)。"""
import os, collections
ON = os.environ.get('CTMUST', '0') == '1'
H3 = {'砦', '前の高値', '出入口'}
_U = collections.defaultdict(set); _MA = {}
def setup(ALL, MA):
    _U.clear(); _MA.clear(); _MA.update(MA)
    for e in ALL: _U[(e['_s'], e['te'], e['v'])].update(e['kinds'])
def _l3(e): return e.get('l3') or {}
def hitA(e): return bool(_U[(e['_s'], e['te'], e['v'])] & H3) and not _l3(e).get('brok')
def hitB(e):
    q = _MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}
    return not hitA(e) and bool(_l3(e).get('has')) and not _l3(e).get('brok') and not ((q.get('sl') if q.get('sl') is not None else -1) >= 0)
def keep(e): return not (ON and (hitA(e) or hitB(e)))
