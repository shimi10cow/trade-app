"""クロック: opens and closes the 24 clock EAs at their times (2026-12). A process of its own next to the live EA (which needs minutes per
M15 step), on the same MT5 account, sharing the app settings file, Telegram and the app's trade records.

Settings (app -> config.clock): {"eas": {"A": {"mode": "auto" | "signal" | "off", "lev": 5, "syms": {"USDJPY": true}}, ...}, "dd_half": false, "holidays": {...}}.
Nothing is traded unless config.running is on, the EA's mode is auto and the symbol is on. lev = position size as a multiple of the account equity.
dd_half (off by default: in the backtest with the current EAs it cost 22 of 289 a year for a drawdown 1.8 smaller): half size while the equity is 10 % or more below its peak.
Safety: every order carries a stop (150 pips, B 40 pips, NASDAQ 5 %); the closing time is also written in the order comment, so a restart or a lost
state file never leaves a trade open; closing goes on even when the EA is stopped; no order is sent more than LATE seconds after its time.
"""
import json
import logging
import re
import time
from pathlib import Path

import pandas as pd

from mt5_ea.live.broker import OrderBlocked

from . import holidays_jpus as H
from . import rules as R

SERVER_TZ, JST = 'Europe/Athens', 'Asia/Tokyo'
MAGIC_BASE = 790000                                  # live EAs 770000-, reservations 780000
KEYS = [(ea, s) for ea in R.EAS for s in R.EAS[ea]]
MAGIC = {k: MAGIC_BASE + i for i, k in enumerate(KEYS)}      # append only: never reorder R.EAS
KEY_OF = {v: k for k, v in MAGIC.items()}
LEV = dict(A=5, A2=5, A3=5, A4=5, B=5, C=1.5, D=1.5, E=5, F=5, G1=10, G2=10, G3=10, G4=10, G5=10, G6=5, H=1.5, J=2.5, K1=2.5, K2=2.5, L=2.5, N=1, N2=1, O=5, S=3)
FACTOR = {('F', 'AUDUSD'): 0.5, ('H', 'US100'): 0.55}       # the author's smaller size for these two
LEV_MAX = 10.0
SL_PIPS, SL_PIPS_B, SL_NQ = 150, 40, 0.05
LATE, LATE_S, LATE_NQ = 60, 120, 300                 # seconds after the time in which an entry is still allowed (user 2026-12-27); S waits for its bar, NASDAQ for the reopening
STALE = 300                                          # a quote older than this = market closed: no order
EQUITY_CAP = 0.16                                    # one order may lose at most this at its stop (10 x at 150 pips is about 10-14 %)
HISTORY_DAYS = 230
# ---- size check that does not trust MT5's own money figures (2026-12-27; the 2026-11-09 accident was a lot size 158 x too big)
CONTRACT = {s: 1.0 if s == R.NQ else 100000.0 for s in R.SYMBOLS}      # units per lot on XM KIWAMI
REF_YEN = dict(USDJPY=161.9, EURUSD=173.3, GBPUSD=207.2, AUDUSD=105.5, USDCHF=161.9, EURJPY=173.3, GBPJPY=207.2, EURGBP=173.3, EURAUD=173.3)   # yen per 1 unit of
REF_YEN[R.NQ] = 25000 * 161.9                        # the first currency (US100: per point-lot), written by hand 2026-12: only to catch wrong orders of magnitude
REF_BAND = (0.6, 1.7)
TOTAL_MAX = 40.0                                     # all open clock positions together, x equity (2017-2026 at the default multiples: 37.5 at most)
RETRY_SEC = 20
name = lambda ea, s: f'CL{ea}@{s}'


def load_json(p, default):
    try: return json.loads(Path(p).read_text(encoding='utf-8'))
    except Exception: return default


def save_json(p, x):
    tmp = Path(str(p) + '.tmp'); tmp.write_text(json.dumps(x, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    for i in range(20):                       # Windows: the rename fails while another process has the file open for a moment
        try: tmp.replace(p); return
        except PermissionError:
            if i == 19: raise
            time.sleep(0.05)


class Settings:
    """The app settings the live EA keeps in a file. Read once a second at most; a read that fails (the file is being written) keeps the last good
    settings for 10 seconds, after that nothing is on."""
    def __init__(self, path): self.path, self.x, self.good, self.tried = path, {}, -1e9, -1e9

    def __call__(self):
        t = time.monotonic()
        if t - self.tried >= 0.9:
            self.tried = t; x = load_json(self.path, None)
            if isinstance(x, dict): self.x, self.good = x, t
        return self.x if t - self.good < 10 else {}



def to_utc(t):
    return pd.DatetimeIndex(t).tz_localize(SERVER_TZ, ambiguous='NaT', nonexistent='NaT').tz_convert('UTC')


jst = lambda t: pd.Timestamp(t).tz_convert(JST).strftime('%Y-%m-%d %H:%M+09:00')
jst_s = lambda t: pd.Timestamp(t).tz_convert(JST).strftime('%Y-%m-%d %H:%M:%S+09:00')


class Clock:
    def __init__(self, broker, config, state_file, kind='demo', notify=None, record=None, official=None):
        """config: function -> the account's app settings; record(action, payload): writes to the app (gas.enqueue)."""
        self.b, self.config, self.kind, self.state_file = broker, config, kind, state_file
        self.notify = notify or (lambda k, t: logging.info('[%s] %s', k, t)); self.record = record or (lambda a, p: None)
        self.state = load_json(state_file, {}); [self.state.setdefault(k, v) for k, v in (('done', {}), ('tickets', {}), ('tries', {}))]
        self.T = None; self._try = None; self._plan = {}; self._cal = None; self.official = official or {}; self._said = {}; self._hver = 0; self._sent = {}; self._why = {}; self._t0 = None

    def save(self): save_json(self.state_file, self.state)

    def say(self, now, key, kind, text, every=900):
        """The same message at most once per `every` seconds."""
        if key in self._said and (now - self._said[key]).total_seconds() < every: return
        self._said[key] = now; self.notify(kind, text)

    # ---- settings
    def clock(self): return (self.config() or {}).get('clock') or {}

    def running(self): return bool((self.config() or {}).get('running'))

    def ea_cfg(self, ea, sym=None):
        """(mode, multiple); mode 'off' when the EA or the symbol is off or anything about the setting is unclear."""
        c = (self.clock().get('eas') or {}).get(ea) or {}; mode = c.get('mode'); sy = c.get('syms') or {}
        v = c.get('lev'); lev = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0      # missing or not a plain number: off, never a guess
        if not 0 < lev <= LEV_MAX: lev = 0.0
        return (mode if mode in ('auto', 'signal') and lev > 0 and (sym is None or sy.get(sym) is True) else 'off'), lev

    def yen_per_lot(self, sym, px):
        """Value of 1 lot in yen from the contract size and the traded pairs' own quotes (not from MT5's profit calculation)."""
        def mid(x):
            b, a = self.b.quote(x)
            if not (b and a and b > 0 and a > 0): raise OrderBlocked(f'{x} の相場が取れず、ロットを検算できない')
            return (a + b) / 2
        q = 'USD' if sym == R.NQ else sym[3:]; uj = mid('USDJPY')
        fx = 1.0 if q == 'JPY' else uj if q == 'USD' else uj / mid('USDCHF') if q == 'CHF' else uj * mid(q + 'USD')
        return CONTRACT[sym] * px * fx

    def check_size(self, sym, lots, px, lev, one, acc):
        """Raises OrderBlocked unless the order really is at most `lev` x the equity by an independent calculation. Returns the real multiple."""
        if str(acc.get('currency', 'JPY')) != 'JPY': raise OrderBlocked(f'口座の通貨が円ではない（{acc.get("currency")}）')
        eq, bal = float(acc['equity']), float(acc['balance'])
        if not (eq > 0 and bal > 0 and 0.3 < eq / bal < 3): raise OrderBlocked(f'有効証拠金 {eq:,.0f} と残高 {bal:,.0f} が離れすぎている')
        m = getattr(self.b, 'mt5', None)
        if m is not None:
            cs = float(m.symbol_info(self.b.name(sym)).trade_contract_size)
            if cs != CONTRACT[sym]: raise OrderBlocked(f'1 ロットの大きさが想定と違う（MT5 {cs:g}、想定 {CONTRACT[sym]:g}）')
        v = self.yen_per_lot(sym, px); ref = CONTRACT[sym] * REF_YEN[sym]
        if not REF_BAND[0] < v / ref < REF_BAND[1]: raise OrderBlocked(f'1 ロットの金額 {v:,.0f} 円が目安 {ref:,.0f} 円と合わない')
        if not 0.93 < one / v < 1.07: raise OrderBlocked(f'1 ロットの金額が 2 通りで合わない（MT5 {one:,.0f} 円、検算 {v:,.0f} 円）')
        real = lots * v / eq
        if not 0 < real <= min(lev * 1.03, LEV_MAX * 1.03): raise OrderBlocked(f'ロットが大きすぎる（設定 {lev:g} 倍、検算 {real:.1f} 倍）')
        held = sum(p.volume * self.yen_per_lot(p.symbol, p.price_open) for p in self.b.positions(set(KEY_OF), strict=True)) / eq
        if held + real > TOTAL_MAX: raise OrderBlocked(f'クロックの合計が資金の {held + real:.0f} 倍になる（上限 {TOTAL_MAX:.0f} 倍）')
        return real

    def equity(self):
        eq = float(self.b.account()['equity']); self.state['peak'] = max(float(self.state.get('peak') or 0), eq); return eq

    def cal(self, now):
        x = self.clock().get('holidays') or {}; k = (now.year, json.dumps(x, sort_keys=True), self._hver)
        if self._cal is None or self._cal[0] != k:
            self._cal = (k, H.Calendar(now.year - 1, now.year + 1, self.official, x)); self._plan = {}
        return self._cal[1]

    # ---- prices
    def bars(self, sym, days):
        d = self.b.bars(sym, days); d = d.rename(columns=dict(o='open', h='high', l='low', c='close')); d.index = to_utc(d.t); return d[d.index.notna()]

    def tables(self, day, cal, now):
        """Tables complete up to the close before `day`, or None (not yet closed / no data: tried again once a minute)."""
        if self.T is not None and self.T.covers(day, cal): return self.T
        if now < R.at(day, 'NY', -420) + pd.Timedelta(minutes=5): return None
        if self._try is not None and (now - self._try).total_seconds() < 60: return None
        self._try = now
        try: T = R.Tables({s: self.bars(s, HISTORY_DAYS) for s in R.SYMBOLS}, fetched=now)
        except Exception as ex:
            self.say(now, 'data', 'error', f'クロック：価格データが取れません（{ex}）。取れるまで、価格を見る EA は入りません'); return None
        if not T.covers(day, cal):
            self.say(now, 'data', 'error', 'クロック：前日分の価格データが足りません。そろうまで、価格を見る EA は入りません'); return None
        self.T = T; return T

    def plan(self, day, cal, now):
        T = self.tables(day, cal, now); k = (day, T is not None)
        if k not in self._plan:
            self._plan = {q: v for q, v in self._plan.items() if abs((q[0] - day).days) < 4}
            o = self._plan[k] = R.orders(day, cal, R.signals(day, cal, T) if T is not None else None)
            if T is not None:                       # so that "no order" can be told apart from "not checked"
                logging.info('plan %s: %s', day, ', '.join(f'{name(x.ea, x.symbol)} {"buy" if x.side == 1 else "sell"} {jst(x.start)[5:16]}' for x in sorted(o, key=lambda x: x.start)) or 'none (S is checked every hour)')
        return self._plan[k]

    # ---- one step (every few seconds)
    def step(self, now=None):
        self._t0 = time.monotonic(); now = now or pd.Timestamp.now('UTC'); self.state.setdefault('since', str(now)); self.exits(now); cal = self.cal(now)
        for day in sorted({(now.tz_convert(JST) + pd.Timedelta(days=k)).date() for k in (-1, 0, 1)}):
            if not cal.fx(day): continue
            for o in self.plan(day, cal, now):
                if o.start <= now: self.try_enter(o, now)
            if day.weekday() in (1, 2, 3) and self.T is not None and self.T.covers(day, cal): self.step_s(day, now)
        cut = str((now - pd.Timedelta(days=10)).date())
        self.state['done'] = {k: v for k, v in self.state['done'].items() if v >= cut}

    def step_s(self, day, now):
        t = now.floor('h'); lt = t.tz_convert(R.TZ['LDN'])
        if lt.date() != day or lt.hour not in R.S_HOURS or (now - t).total_seconds() > LATE_S: return
        for sym in R.FX9:
            sid = f'S|{sym}|{day}'; chk = f'S?|{sym}|{t:%Y%m%d%H}'
            if sid in self.state['done'] or chk in self.state['done']: continue
            if self.ea_cfg('S', sym)[0] == 'off' or not self.running(): continue
            try: b = self.bars(sym, 4)
            except Exception as ex: self.say(now, 'S' + sym, 'error', f'クロック S {sym}：価格データが取れません（{ex}）'); continue
            end = b.index + pd.Timedelta(minutes=15)
            if (not len(b) or end[-1] < t) and (now - t).total_seconds() < 60: continue        # the bar that just closed is not there yet
            if not len(b) or end[-1] < t - pd.Timedelta(minutes=30): continue                    # no market

            def price(x):
                i = end.searchsorted(x, side='right') - 1; return float(b.close.iloc[i]) if i >= 0 else None
            self.state['done'][chk] = str(now.date())
            o = R.s_check(day, sym, R.atr14(self.T, sym, day), price, now)
            if o is None: continue
            if o.start < t: self.state['done'][sid] = str(now.date()); continue                  # the first hour is over: this day's S is gone
            self.try_enter(o, now)

    # ---- entries
    def try_enter(self, o, now):
        done = self.state['done']
        if o.id in done: return
        if (now - self._sent.get(o.id, now - pd.Timedelta(days=1))).total_seconds() < RETRY_SEC: return   # give MT5 time to show a position before trying again
        late = (now - o.start).total_seconds(); mode, lev = self.ea_cfg(o.ea, o.symbol)
        if late > (LATE_NQ if o.symbol == R.NQ else LATE_S if o.ea == 'S' else LATE):
            done[o.id] = str(now.date()); why = self._why.pop(o.id, None)
            if mode != 'off' and self.running() and late < 86400 and str(o.start) >= self.state.get('since', ''):       # never a silent miss (nothing is known of the time before the first start)
                t = f'{late:.0f} 秒' if late < 600 else f'{late / 60:.0f} 分'
                self.notify('signal' if why == '休場' else 'error', f'クロック 見送り {name(o.ea, o.symbol)} {"買い" if o.side == 1 else "売り"}（予定 {jst(o.start)[5:16]}）：{why + "のため" if why else t + "遅れのため"}')
                self.log_time(o, name(o.ea, o.symbol), None, f'{late:.0f}', '', f'見送り（{why or "遅れ"}）')
            self.save()
            return
        if mode == 'off' or not self.running(): return                                       # switched on within the window: still allowed
        key = name(o.ea, o.symbol); side_j = '買い' if o.side == 1 else '売り'; cm = f'{key} x{o.end:%m%d%H%M}'
        try:
            q = self.b.server_now(o.symbol); age = (now - to_utc([q])[0]).total_seconds() if q is not None else 1e9
            if not age < STALE: self._why[o.id] = '休場'; return                                                           # market closed: wait inside the window
            if any(p.comment == cm or abs((now - to_utc([p.time])[0]).total_seconds()) < 1200 for p in self.b.positions({MAGIC[o.ea, o.symbol]}, strict=True)):
                done[o.id] = str(now.date()); return                                                 # already in: never a second order
            bid, ask = self.b.quote(o.symbol); px = ask if o.side == 1 else bid; sp = self.b.spec(o.symbol)
            dist = px * SL_NQ if o.symbol == R.NQ else (SL_PIPS_B if o.ea == 'B' else SL_PIPS) * R.pip(o.symbol); sl = px - o.side * dist
            eq = self.equity(); lev *= FACTOR.get((o.ea, o.symbol), 1.0)
            if self.clock().get('dd_half') is True and eq <= self.state['peak'] * 0.9: lev /= 2
            one = px / sp.tick_size * sp.tick_value                                              # value of 1 lot in the account currency
            lots = min(int(lev * eq / one / sp.volume_step + 1e-9) * sp.volume_step, sp.volume_max); lots = round(lots, 8)
            risk = lots * sp.loss_per_lot(dist)
        except Exception as ex:
            self._why[o.id] = '準備ができない'; self.say(now, o.id, 'error', f'クロック {key}：注文の準備ができません（{ex}）'); return
        rec = dict(account=self.kind, ea=key, symbol=o.symbol, side=o.side, signal_time=jst(o.start), price=px, spread=ask - bid, sl=sl, tp='', lots=lots,
                   risk_jpy=round(risk), mult=round(lev, 3), weight=1, note=f'資金の{lev:g}倍・決済 {jst(o.end)[5:16]}', reason=f'クロック {o.ea} {R.TITLE[o.ea]}')
        if lots < sp.volume_min:
            done[o.id] = str(now.date()); self.record('eaSignal', dict(rec, status='最小ロットに届かない'))
            self.notify('signal', f'クロック 見送り {key} {side_j}：資金の {lev:g} 倍では最小ロット {sp.volume_min:g} に届きません'); return
        if mode == 'signal':
            done[o.id] = str(now.date()); self.record('eaSignal', dict(rec, status='シグナルのみ'))
            self.notify('signal', f'クロック シグナル {key} {side_j} {px:.5g}（決済 {jst(o.end)[5:16]}）'); return
        try: real = self.check_size(o.symbol, lots, px, lev, one, self.b.account())
        except Exception as ex:
            done[o.id] = str(now.date()); self.notify('error', f'クロック 注文を止めました {key} {side_j} {lots:g}lot：{ex}')
            self.record('eaSignal', dict(rec, status=f'注文を止めた：{ex}'[:200])); return
        tries = self.state['tries'][o.id] = self.state['tries'].get(o.id, 0) + 1
        if tries >= 3: done[o.id] = str(now.date()); self.state['tries'].pop(o.id)
        self.save(); self._sent[o.id] = now
        try: r = self.b.open(o.symbol, o.side, lots, sl, None, MAGIC[o.ea, o.symbol], cm, max_loss=risk, equity_cap=EQUITY_CAP)
        except OrderBlocked as ex:
            done[o.id] = str(now.date()); self.save(); self.notify('error', f'クロック 注文を止めました {key} {side_j} {lots}lot：{ex}')
            self.record('eaSignal', dict(rec, status=f'注文を止めた：{ex}'[:200])); return
        except Exception as ex:
            self.save(); self._why[o.id] = '注文が通らない'; self.say(now, o.id + 'x', 'error', f'クロック {key} {side_j}：注文が通りません（{ex}）'); return
        done[o.id] = str(now.date()); self.state['tries'].pop(o.id, None)
        self.state['tickets'][str(r['ticket'])] = dict(key=key, end=str(o.end), risk_jpy=risk, sym=o.symbol, side=o.side); self.save()
        pc = late + (time.monotonic() - self._t0 if self._t0 is not None else 0)                  # from the rule's time to the filled order, by the PC's clock
        t = self.after_fill(r, lots, key); fill = t if t is not None else o.start + pd.Timedelta(seconds=pc)     # MT5's own fill time: right even when the PC's clock is not
        lag = (fill - o.start).total_seconds(); self.log_time(o, key, fill, f'{lag:.0f}', f'{pc:.1f}', '入った'); at = f'{jst_s(fill)[11:19]}（予定から {lag:.0f} 秒）'
        self.notify('entry', f'クロック エントリー {key} {side_j} {r["price"]:.5g} {r["volume"]}lot（資金の {real:.1f} 倍・設定 {lev:g} 倍、損切りで −{risk:,.0f} 円）損切り {sl:.5g} 決済 {jst(o.end)[5:16]}・約定 {at}')
        self.record('eaTradeOpen', dict(rec, ticket=r['ticket'], fill=r['price'], lots=r['volume'], entry_time=jst_s(fill), note=f'約定 {at}・' + rec['note']))

    def log_time(self, o, key, fill, lag, pc, what):
        """One line per entry and per missed entry in entry_times.csv beside the state file."""
        try:
            f = Path(self.state_file).with_name('entry_times.csv'); new = not f.exists()
            with open(f, 'a', encoding='utf-8-sig' if new else 'utf-8') as h:
                if new: h.write('EA,売買,予定(日本時間),約定(日本時間),予定からの秒,PCの時計での秒,結果\n')
                h.write(f'{key},{"買い" if o.side == 1 else "売り"},{jst_s(o.start)[:19]},{jst_s(fill)[:19] if fill is not None else ""},{lag},{pc},{what}\n')
        except Exception as ex: logging.warning('entry_times.csv: %s', ex)

    def after_fill(self, r, lots, key):
        """The position MT5 really holds must not be larger than the order: otherwise close it at once. Returns the fill time in UTC (None: not found)."""
        t = None
        try: ps = [p for p in self.b.positions(set(KEY_OF), strict=True) if p.ticket == r['ticket']]
        except Exception as ex: self.notify('error', f'クロック {key}：入ったロットを確かめられません（{ex}）。MT5 を見てください'); return
        for p in ps:
            t = to_utc([p.time])[0]
            if p.volume > lots * 1.001:
                self.notify('error', f'クロック {key}：注文 {lots:g}lot に対して {p.volume:g}lot 入ったので、すぐ決済します')
                try: self.b.close(p, 'CL size error')
                except Exception as ex: self.notify('error', f'クロック {key}：決済が通りません（{ex}）。手で決済してください')
        return t

    # ---- exits
    def end_of(self, p, now):
        i = self.state['tickets'].get(str(p.ticket))
        if i: return pd.Timestamp(i['end'])
        m = re.search(r' x(\d{8})', p.comment or '')
        if m:                                       # state lost: the time in the comment (no year: the nearest one)
            c = []
            for y in (now.year - 1, now.year, now.year + 1):
                try: c.append(pd.Timestamp(f'{y}{m.group(1)}', tz='UTC') if len(m.group(1)) == 8 else None)
                except ValueError: pass
            return min(c, key=lambda t: abs(t - now)) if c else None
        return None

    def exits(self, now):
        try: ps = self.b.positions(set(KEY_OF), strict=True)
        except Exception as ex: self.say(now, 'pos', 'error', f'クロック：保有の一覧が取れません（{ex}）'); return
        for p in ps:
            end = self.end_of(p, now)
            if end is None:
                if now - to_utc([p.time])[0] > pd.Timedelta(hours=30): end = now                 # no time known: longer than any rule holds
                else: self.say(now, f'e{p.ticket}', 'error', f'クロック #{p.ticket}：決済の時刻が分かりません。手で確認してください', 3600); continue
            if now < end: continue
            try: self.b.close(p, 'CL time exit')
            except Exception as ex: self.say(now, f'c{p.ticket}', 'error', f'クロック #{p.ticket} {p.symbol}：時刻の決済が通りません。続けて試します（{ex}）')

    def sweep(self, now, deal_reader=None):
        """Tickets that are closed now (time exit, stop or by hand): write the result once the closing deal is found (3 days at most)."""
        try: self.equity(); live = {str(p.ticket) for p in self.b.positions(set(KEY_OF), strict=True)}
        except Exception: return
        for t, i in list(self.state['tickets'].items()):
            if t in live: i.pop('gone', None); continue
            px = pr = et = None
            if deal_reader:
                try: px, pr, et = deal_reader(int(t))
                except Exception as ex: logging.warning('deal %s: %s', t, ex); continue
                if px is None and now - pd.Timestamp(i.setdefault('gone', str(now))) < pd.Timedelta(days=3): continue
            risk = float(i.get('risk_jpy') or 0)
            self.record('eaTradeClose', dict(account=self.kind, ticket=t, ea=i['key'], exit=px, profit=pr, exit_time=jst(to_utc([et])[0]) if et is not None else '',
                                             R=pr / risk if pr is not None and risk else ''))
            self.notify('exit', f'クロック 決済 {i["key"]} #{t} 損益 {round(pr) if pr is not None else "?"}円'); del self.state['tickets'][t]
        self.save()

    # ---- holidays: once a week against the Cabinet Office list
    def check_holidays(self, now, fetch=H.official_japan):
        if self._said.get('hol') is not None and now - self._said['hol'] < pd.Timedelta(days=7): return
        self._said['hol'] = now
        try: o = fetch()
        except Exception as ex: logging.warning('holiday list not read: %s', ex); return
        if len(o) < 100: return
        self.official = o; a, b = H.differences({d: n for d, n in o.items() if d.year >= now.year}); self._hver += 1
        try: save_json(Path(self.state_file).with_name(f'clock_holidays_{self.kind}.json'), dict(at=str(now.tz_convert(JST).date()), add=[str(x) for x in a], remove=[str(x) for x in b]))   # the live EA passes it on to the app
        except OSError as ex: logging.warning('holidays file: %s', ex)
        if a or b: self.notify('error', f'日本の祝日が計算と違います。内閣府の表に合わせます：追加 {[str(x) for x in a]} 削除 {[str(x) for x in b]}')
