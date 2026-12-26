# 12/26: check the view counts against the frozen v1. Prints settings that changed and marks that moved, per TF,
# and the score on the user's answers (v3: 785 / 807, answers to DWV8). Exit 1 when anything differs, so a rule change can't slip in unnoticed.
import json, sys, subprocess
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths
R=paths.RES+'/'; S=paths.OUT+'/'
bad=0
for tf in ('W1','D1','H4','H1'):
    c0=json.load(open(R+f'vwave_cfg_{tf}_v3.json')); c1=json.load(open(S+f'vwave_cfg_{tf}.json'))
    dc={k:(c0.get(k),c1.get(k)) for k in set(c0)|set(c1) if c0.get(k)!=c1.get(k)}
    m0={(m['t'],m['vw'],m['txt']) for m in json.load(open(R+f'vwave_{tf}_v3.json'))}; m1={(m['t'],m['vw'],m['txt']) for m in json.load(open(S+f'vwave_{tf}.json'))}
    print(tf, '設定の違い:', dc or 'なし', '| 点の違い: 固めた方だけ', len(m0-m1), '・今だけ', len(m1-m0))
    bad|=bool(dc or m0^m1)
out=subprocess.run([sys.executable,os.path.join(paths.HERE,'score4.py')],capture_output=True,text=True).stdout.strip(); print('あなたの答えと:', out)
if '785 / 807' not in out: bad=1
print('v3 と同じ' if not bad else '★ v3 と違う（決まりを変えたなら、DECISION_TREE.md と v3 を更新する）'); sys.exit(bad)
