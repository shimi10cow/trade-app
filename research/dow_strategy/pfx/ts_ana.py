import sys, pandas as pd, numpy as np
ea, sym = sys.argv[1], sys.argv[2]
f = pd.concat([pd.read_pickle(f'ts_{ea}_{t}_{sym}.pkl') for t in ('anc', 'old', 'p')], ignore_index=True)
def t5(v):
    v = np.sort(np.asarray(v)); k = max(1, int(len(v) * .05)); return v[:-k].mean()
print(f'{ea}@{sym} n={len(f)} base {f.R.mean():+.3f} top5%除く {t5(f.R):+.3f}')
print('extension medians: run24 %.2f stretch %.2f risk4 %.2f' % (f.run24.median(), f.stretch.median(), f.risk4.median()))
grp = {'run24>=2': f.run24 >= 2, 'run24>=1.5': f.run24 >= 1.5, 'stretch上1/3': f.stretch >= f.stretch.quantile(2/3),
       'risk4上1/3': f.risk4 >= f.risk4.quantile(2/3), 'それ以外(run24<1.5)': f.run24 < 1.5}
print('\n[1] N本後に +X R 未満で残っている取引の、その後の結果（平均R / 件数）')
for N in (16, 32, 48, 96):
    for X in (0.5, 1.0):
        line = f'N={N:3d} X={X}: '
        for g, m in grp.items():
            st = m & (f[f'alive{N}'] == 1) & (f[f'mfe{N}'] < X); ok = m & (f[f'alive{N}'] == 1) & (f[f'mfe{N}'] >= X)
            line += f'| {g} 停滞 {f.R[st].mean():+.2f}({st.sum()}) 伸び {f.R[ok].mean():+.2f}({ok.sum()}) '
        print(line)
print('\n[2] ルールを各グループだけに付けた時の全体の平均R（基準との差）/ 3期間 / 上位5%除く')
res = []
for g, m in grp.items():
    for c in [c for c in f.columns if c.startswith('R_')]:
        R2 = np.where(m, f[c], f.R)
        per = [R2[(f.tag == t).to_numpy()].mean() for t in ('anc', 'old', 'p')]
        res.append(dict(grp=g, rule=c, d=R2.mean() - f.R.mean(), mean=R2.mean(), t5=t5(R2), anc=per[0], old=per[1], p=per[2],
                        hit=int((m & (f[c] != f.R)).sum())))
r = pd.DataFrame(res).sort_values('d', ascending=False)
base = [f.R[f.tag == t].mean() for t in ('anc', 'old', 'p')]
print('base anc/old/p', ['%+.3f' % b for b in base])
print(r.head(25).to_string(index=False, float_format='%+.3f'))
print('...worst'); print(r.tail(5).to_string(index=False, float_format='%+.3f'))
