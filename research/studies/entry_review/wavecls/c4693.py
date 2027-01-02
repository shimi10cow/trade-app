"""1/2: 保存した 4,693 件を読む（作り直しは wavecls/mk4693.py）。rep4re7 と同じ名前を出す：L, c, COL, WS, HZK, ks, h4n, dn, n。"""
import pickle, datetime
yr = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC).year
r = lambda L: 100 * sum(e['okc'] for e in L) / len(L) if L else None
L = pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/L4693.pkl', 'rb'))
def c(L):
    if len(L) < 30: return f'（{len(L)}）' if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    return f"**{r(L):.0f}%**（{len(L)}）{r(h) or 0:.0f}/{r(k) or 0:.0f}"
dn = lambda e: ((e['lab'].get('D1') or {}).get('own') or {}).get('n')
n = lambda e: (((e.get('lab') or {}).get('H1') or {}).get('own') or {}).get('n')
ks = lambda e: e['_ks']; h4n = lambda e: e['_h4n']
WS = ['押し 2波', '押し 4波', '押し 6波', '押し 8波以上']
HZK = {'砦', '前の高値', '出入口', '2回止まった', 'ダブルボトムのネック'}
COL = [('全体', lambda e: True), ('日足 1', lambda e: dn(e) == 1), ('日足 2', lambda e: dn(e) == 2), ('日足 3', lambda e: dn(e) == 3), ('日足 4', lambda e: dn(e) == 4), ('日足 6〜8', lambda e: dn(e) in (6, 8))]
