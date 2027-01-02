"""1/2 あなた「4693 を残していい」: 今の条件の後の 4,693 件（rep4re7 の L）を一度だけ保存する。次からは wavecls/c4693.py で読む（5〜6 分 → 1〜2 分）。"""
import runpy, io, contextlib, pickle
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4re7.py')
L = G['L']
for e in L: e['_ks'] = set(G['ks'](e)); e['_h4n'] = G['h4n'](e)
pickle.dump(L, open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/L4693.pkl', 'wb')); print(len(L), G['c'](L))
