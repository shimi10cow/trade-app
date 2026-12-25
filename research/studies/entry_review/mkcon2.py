exec(open('mkcon.py').read().split("look=[]\ndef gl")[0])
K=json.load(open('h_e4f266.json'))
def gl(x): return '・'.join(l['lab'] for l in x['lns'] if l['lab'] not in('自動のネック','その前の高値','その前の安値')) or 'なし'
NK="線：緑・紫＝根拠のトレンドライン、水色＝根拠の水平線と自動の M15 ネック、灰色の点線＝その一つ前の M15 の高値（売りは安値）。"
look=[]
for s in ['03-08-30 00:15','10-07-22 19:45','10-05-21 13:15','18-02-22 07:45','04-01-22 19:00','03-11-11 08:30']:
    x=item(len(look)+1,'ネックの定義',s)
    hi='高値' if x['s']>0 else '安値'
    x['q']=x['text']=(f"【ネックの定義】自動は M15 の{hi}（水色「自動のネック」）を抜けて入った。この{hi}は、M15 で{hi}を何回か更新している途中の{hi}。"
        f"あなたの定義＝「M15 が調整（逆向きのトレンド）になってから、1 回目（か 2 回目）の切り上げの{hi}がネック。3 回 4 回伸びている所の{hi}はネックではない」。"
        f"聞きたい事：ここの水色はネック？ 違うなら、本当のネック（あれば）に横線を引いて。入るか見送るかも。 "+NK)
    look.append(x)
for s in ['10-06-01 23:30','10-08-25 20:15','10-03-02 21:15','10-04-27 19:30','18-03-22 19:45','03-09-18 23:30']:
    x=item(len(look)+1,'切り上げなし',s)
    lo,hi=('安値','高値') if x['s']>0 else ('高値','安値')
    x['q']=x['text']=(f"【M15 の切り上げ】自動は M15 ダウ転換として入ったが、入る直前の M15 の{lo}は、その前の{lo}より{'下' if x['s']>0 else '上'}（切り上げていない）。"
        f"18-05-16 01:30 であなたは「M15 で切り上げていないので、ダウができていない。きっかけとしておかしい」と答えた。"
        f"聞きたい事：ここも同じ（ダウができていない）？ それとも入っていい形？ "+NK)
    look.append(x)
for x in look:
    x['pts'][0]['c'][0]['t']=x['q']; x['pts'][1]=dict(k='根拠',c=[dict(t=gl(x),s='g')])
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
for x in look: print(x['kind'],x['when'],gl(x))
