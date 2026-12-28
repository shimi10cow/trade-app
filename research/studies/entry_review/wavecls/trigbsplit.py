# 12/28 (user: 「A でやってみたい」): the 123 entries TRIGB=1 adds (後だけ) split by what is known at the entry, next to the entries both rules have (両方) → results/trigb_split_4y.md
import json, datetime, statistics as st
SP='/tmp/claude-0/s/784052288241/scratchpad'; YS=(2010,2013,2017,2023); R='results/trignb_4y'
ld=lambda d:[e for y in YS for e in json.load(open(f'{SP}/{d}/wide_{y}.json'))]
A,B=ld('trign_m'),ld('trignb'); KA={(e['v'],e['t0']) for e in A}
NEW=[e for e in B if (e['v'],e['t0']) not in KA]; OLD=[e for e in B if (e['v'],e['t0']) in KA]
LB={(x['te'],x['v']):x for x in json.load(open(f'{R}/labels.json'))}; MA=json.load(open(f'{R}/h1ma.json'))
def cell(g):
    if not g: return '—'
    p=sum(e['mfe']>=2 for e in g)/len(g); return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f}"
def fbin(x,cuts,lab):
    for c,l in zip(cuts,lab):
        if x<c: return l
    return lab[-1]
def bot_when(e):   # the bottom (ダウ転換) or the 2nd bottom (ダブル): before the touch or after
    nk=e.get('nk') or {}; tb=nk.get('tb'); return '—' if tb is None else ('底は触れる前' if tb<e['t0'] else '底は触れた後')
def bot_line(e):   # the bottom vs the line at the bottom's time (ATR4, + = above the line for a buy)
    nk=e.get('nk') or {}
    if nk.get('tb') is None: return '—'
    d=e['v']*(nk['pb']-(nk['lv']+nk.get('sl',0)*(nk['tb']-e['t0'])))/e['a4']
    return fbin(d,(-0.5,0,0.3),('線より 0.5 ATR4 超え割った','線を 0〜0.5 割った','線の上 0〜0.3','線の上 0.3 超え'))
def wv(tf):
    def f(e):
        x=LB.get((e['te'],e['v'])); s=x and x['lab'].get(tf,{}).get('own')
        return '数えなし' if not s else f"{s['ph']} {s['n'] if s['n']<=5 else '6 以上'}"
    return f
def ma(e):
    m=MA.get(f"{e['te']},{e['v']}")
    if not m: return '—'
    return ('クロス済み・75 が向きに傾く' if m['ok'] else 'クロス済み・75 は逆か平ら' if m['x'] else 'クロス前（20 が逆側）')
CUT=[('形',lambda e:'ダブル' if 'ダブル' in e['trig'] else 'ダウ転換'),
     ('線の種類',lambda e:'TL' if any('TL' in z for z in e['line'].split('・')) else '水平線'),
     ('根拠',None),
     ('底を付けた時',bot_when),('底と線（底を付けた時の線の値段と比べる）',bot_line),
     ('出入口・ネックの大きさ（底から、ATR4）',lambda e:'—' if (e.get('nk') or {}).get('pr') is None else fbin(e['nk']['pr'],(0.8,1.2,2),('0.5〜0.8','0.8〜1.2','1.2〜2','2 以上'))),
     ('触れてから入るまで',lambda e:fbin((e['te']-e['t0'])/60,(1,4,12),('1 時間未満','1〜4 時間','4〜12 時間','12 時間以上'))),
     ('損切り幅（ATR4）',lambda e:fbin(e['Ra4'],(0.8,1.3,2),('0.8 未満','0.8〜1.3','1.3〜2','2 以上'))),
     ('H1 の 20・75',ma),('波（D1、自分の向き）',wv('D1')),('波（H4、自分の向き）',wv('H4')),('波（H1、自分の向き）',wv('H1')),
     ('年',lambda e:str(datetime.datetime.fromtimestamp(e['te']*60,datetime.UTC).year))]
L=['# 底の取り方を直して（TRIGB=1）新しく増えた入りを分ける（1.9 ATR7、4 年）','',f'後だけ＝直した後だけで入った {len(NEW)} 件。両方＝前の決まりでも入った触れ {len(OLD)} 件（直した後の入り）。セルは「2R（件数）1 回あたりの R」。','']
for t,f in CUT:
    if f is None:
        ks=sorted({z for e in B for z in e['line'].split('・')},key=lambda k:-sum(k in e['line'].split('・') for e in NEW)); g=lambda E,k:[e for e in E if k in e['line'].split('・')]
    else:
        ks=sorted({f(e) for e in B},key=lambda k:-sum(f(e)==k for e in NEW)); g=lambda E,k,f=f:[e for e in E if f(e)==k]
    L+=[f'## {t}','','| | 後だけ | 両方 |','|---|---|---|']+[f'| {k} | {cell(g(NEW,k))} | {cell(g(OLD,k))} |' for k in ks]+['']
open('results/trigb_split_4y.md','w').write('\n'.join(L)); print('\n'.join(L))
