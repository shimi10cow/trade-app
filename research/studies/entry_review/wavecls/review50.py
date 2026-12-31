# 12/31 review50: あなた「両方（TL と水平線）は純粋な H4 の水平線を入れてるの？もう一回出し直して」→ results/eu21c/review50.md（読むだけ）。
#  review49 の水平線を 3 つに分ける：H4 の水平線（前の高値・砦・2回止まった）・ネック（M15 のダブルボトムのネック）・出入口。表は 水平線の種類 × TL の時間足。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review49.py').read().split("o = ['# 根拠の組み合わせ別")[0]
exec(src)
HZ4 = ('前の高値', '砦', '2回止まった')
def hzl(e):
    ks = {g['k'] for g in e['_gx1'] if 'p1' not in g}
    if ks & set(HZ4): return 'H4 の水平線'
    n, d = any('ネック' in k for k in ks), '出入口' in ks
    return 'ネック・出入口' if n and d else 'ネック' if n else '出入口' if d else 'なし'
def tll(e):
    tf = {g['k'].split()[-1] for g in e['_gx1'] if 'p1' in g}
    return 'なし' if not tf else '日足を含む' if 'D1' in tf else 'H1・H4' if tf == {'H1', 'H4'} else 'H4' if tf == {'H4'} else 'H1'
RH = ['H4 の水平線', 'ネック', '出入口', 'ネック・出入口', 'なし']; CT = ['なし', 'H1', 'H4', 'H1・H4', '日足を含む']
def cell(g, a2on):
    if not g: return '—'
    x = [e['r2'] for e in g if e['r2'] is not None]
    return f"{len(g)} 件・{p2(g):.0f}%" + (f"・{np.mean(x):+.2f}" if a2on and x else '')
o = ['# 根拠の組み合わせ別（水平線を 3 つに分けた。触れた後に届いた線も入れた根拠、カット 1・2 の後）', '',
     'H4 の水平線＝前の高値・砦・2回止まった（どれか 1 つでもあれば、ネックや出入口が一緒でもこちら）。ネック＝M15 のダブルボトムのネック。各欄：件数・2R・（枝だけ）A2 の 1 件あたり。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨', lambda e: True)):
    for sn, base in (('土台', lambda e: True), ('枝', lambda e: e['ma'].get('x') and e['pbn'] >= 2)):
        G = [e for e in L2 if f(e) and base(e) and keep(e, '1')]
        o += [f'## {lab}・{sn}（{len(G)} 件・2R {p2(G):.0f}%）', '', '| 水平線 ＼ TL | ' + ' | '.join('TL ' + c for c in CT) + ' | 合計 |', '|---' * (len(CT) + 2) + '|']
        for r in RH:
            row = [cell([e for e in G if hzl(e) == r and tll(e) == c], sn == '枝') for c in CT]
            o.append(f"| {r} | " + ' | '.join(row) + f" | {cell([e for e in G if hzl(e) == r], sn == '枝')} |")
        o.append('| 合計 | ' + ' | '.join(cell([e for e in G if tll(e) == c], sn == '枝') for c in CT) + f" | {cell(G, sn == '枝')} |"); o.append('')
open(f'{ER}/results/eu21c/review50.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
