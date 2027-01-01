# 1/1 a2all: あなた「まず全体の成績を出して、本線のやつ出そうか。本線の縛り方（H4 4・6 波）を変えた方がいいかも見たい」
#  → results/<dir>/a2_all.json {"te,v": [A2 の R, 持った分, 終わり方]}。重なりなし（dup 1）の全部の入り。A2＝+1.5R から H1 のスイングで追う（exit1.py の sim と同じ、15 分足で 60 日、スプレッドなし）。
#  使い方：python3 a2all.py EURUSD
import sys, json, time
SYM = sys.argv[1]; ER = '/home/user/trade-app/research/studies/entry_review'
D = {'EURUSD': 'eu21c', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'CADJPY': 'cj21', 'EURJPY': 'ej21', 'USDCHF': 'uf21', 'AUDUSD': 'au21c', 'USDJPY': 'uj21', 'USDCAD': 'uc21', 'GBPUSD': 'gu21', 'CHFJPY': 'cf21'}[SYM]
src = open(f'{ER}/wavecls/exit1.py').read()
head = src.split("exec(open(f'{ER}/wavecls/review17.py')")[0]
body = src.split("SYMS = {'ユーロドル': 'EURUSD'}; DAYS = 60")[1].split("DATA = {nm: prep")[0]
exec(head); exec("DAYS = 60" + body)
E = [e for e in json.load(open(f'{ER}/results/{D}/all.json')) if e['dup'] == 1]
Dt = prep(SYM); out = {}; t0 = time.time()
for e in E:
    r, hd, how = sim(e, Dt, 1.5); out[f"{e['te']},{e['v']}"] = [round(float(r), 3), int(hd), how]
json.dump(out, open(f'{ER}/results/{D}/a2_all.json', 'w')); print(SYM, len(out), f'{time.time() - t0:.0f}s')
