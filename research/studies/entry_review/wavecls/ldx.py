# 12/30 ldx: あなた「離れすぎはデータ見てみよう。TL と水平線で分けた方がよいかも」→ results/aud21/ldx.md（読むだけ、回し直しなし）
#  離れ＝入った値段と根拠の線（触れた時の線の値段）の差 ÷ ATR4（記録の ldx）。2 段目の後 keep2a。届いた率・期待値は cmpsymR と同じ。
#  あわせて、調整TL が引けていたか（ct4・ct1）の件数も数える（あなた「調整TL が引けた場合にマストにするか検討してもよいかも。今までちゃんと引けてないから」）
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/cmpsymR.py').read(); exec(src.split("W6 = ")[0])
lk = lambda e: '水平線あり' if lt(e) in ('水平線だけ', '水平線と TL') else 'TL だけ'
BINS = [('1 未満', 0, 1), ('1〜2', 1, 2), ('2〜3', 2, 3), ('3 以上', 3, 99)]
out = ['# 根拠の線からの離れ（入った値段 − 線、ATR4）× 線の種類（2 段目の後 keep2a）', '',
       f'全体：ユーロドル {len(EU)} 件 届いた率 {cell(EU)}%・期待値 {evc(EU)}　AUDUSD {len(AU)} 件 届いた率 {cell(AU)}%・期待値 {evc(AU)}', '',
       '届いた＝損切りに当たる前に nR 伸びた。期待値＝nR で利確・届かなければ −1R とした目安。判定は cmpsymR と同じ仮の幅（全体より期待値 ±0.2R が両方で「強・弱」）。', '']
for E, nm in ((EU, 'ユーロドル'), (AU, 'AUDUSD')):
    q = sorted(e['ldx'] for e in E); out.append(f'{nm} の離れ：中央 {q[len(q)//2]:.2f}・上から 1/4 {q[3*len(q)//4]:.2f}・上から 1/10 {q[9*len(q)//10]:.2f} ATR4')
out.append('')
out += table('離れ（全部）', [(b, lambda e, a=a, c=c: a <= e['ldx'] < c) for b, a, c in BINS])
for k in ('水平線あり', 'TL だけ'):
    out += table(f'離れ × {k}', [(b, lambda e, a=a, c=c, k=k: lk(e) == k and a <= e['ldx'] < c) for b, a, c in BINS])
out += table('調整TL が引けていたか（今の仕分け＝その足のダウの向き。記録 ctbH4・ctbH1＝入る前 5 日以内に引けて、入る前に割れた調整TL があった）', [
    ('H4 か H1 の調整TL あり（割れてから入った）', lambda e: e['ctbH4'] or e['ctbH1']), ('H1 だけあり', lambda e: e['ctbH1'] and not e['ctbH4']), ('H4 あり', lambda e: e['ctbH4']), ('どちらもなし（素通り）', lambda e: not (e['ctbH4'] or e['ctbH1']))])
open(f'{ER}/results/aud21/ldx.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
