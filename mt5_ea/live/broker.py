"""Broker access for the live EAs (2026-10-24): one interface, two implementations.

  MT5Broker   : the XM KIWAMI account through the MetaTrader5 package (Windows, terminal logged in)
  PaperBroker : a simulated account for tests / dry runs on this machine: fills market orders at the given price,
                checks stops / targets on every new bar (stop first, like the research)

Bars are M15 in broker (server) time, columns t, o, h, l, c, closed bars only.
Positions carry: ticket, symbol (logical, e.g. XAUUSD), side (+1/-1), volume, price_open, sl, tp, magic, comment, time.
"""
import logging
import time
from dataclasses import dataclass, field

import pandas as pd

from .sizing import SymbolSpec

XM_SYMBOLS = {'XAUUSD': 'GOLD#', 'XAGUSD': 'SILVER#', 'JP225': 'JP225Cash#', 'US500': 'US500Cash#', 'US100': 'US100Cash#', 'US30': 'US30Cash#',
              'EURUSD': 'EURUSD#', 'USDJPY': 'USDJPY#', 'AUDJPY': 'AUDJPY#', 'BTCUSD': 'BTCUSD#', 'ETHUSD': 'ETHUSD#',
              'EURJPY': 'EURJPY#', 'GBPJPY': 'GBPJPY#', 'GBPUSD': 'GBPUSD#', 'AUDUSD': 'AUDUSD#',   # 2026-11-15: D@ EAs (eas/dsc.py)
              'USDCHF': 'USDCHF#', 'USDCAD': 'USDCAD#', 'CADJPY': 'CADJPY#', 'CHFJPY': 'CHFJPY#'}   # 2026-11-18: DR@
# Names differ between XM account types (KIWAMI '#', Standard none, Micro 'micro', demo servers ...): try these bases in order,
# each with the suffixes below, then fall back to any symbol on the account whose name starts with a base.
XM_BASES = {'XAUUSD': ['GOLD', 'XAUUSD'], 'XAGUSD': ['SILVER', 'XAGUSD'], 'JP225': ['JP225Cash', 'JP225'], 'US500': ['US500Cash', 'US500'], 'US100': ['US100Cash', 'US100', 'NAS100'],
            'US30': ['US30Cash', 'US30'], 'BTCUSD': ['BTCUSD'], 'ETHUSD': ['ETHUSD'], 'NGAS': ['NGASCash', 'NGAS', 'NATGAS'],
            'OIL': ['OILCash', 'OIL']}
SUFFIXES = ['#', '', '.', 'micro', '#.']


@dataclass
class Position:
    ticket: int
    symbol: str
    side: int
    volume: float
    price_open: float
    sl: float
    tp: float
    magic: int
    comment: str
    time: pd.Timestamp


GUARD_MAX_LOSS = 0.055       # one EA order may never lose more than this share of the equity at its stop. 2026-12-28 (user): 5% -> 5.5%, because the
                             # app's risk goes up to 5% and a price move between sizing and sending could stop a correct order


class MT5Broker:
    def __init__(self, deviation=20):
        import os
        import MetaTrader5 as mt5
        self.mt5 = mt5; self.deviation = deviation; self._names = {}
        path = os.getenv('EA_MT5_PATH', '').strip()          # which terminal (demo / live copies) this process uses
        self.path = path
        if not (mt5.initialize(path) if path else mt5.initialize()):
            raise RuntimeError(f'MT5 initialize failed: {mt5.last_error()}')

    # ---- connection (2026-12-15: an MT5 update restarted the terminal and every call returned None until the EA was restarted)
    def connected(self):
        try:
            return self.mt5.account_info() is not None
        except Exception:
            return False

    def reconnect(self, login=None):
        """Attach to the terminal again (starts it when it is closed). True only when it is back on the same account."""
        try:
            self.mt5.shutdown()
        except Exception:
            pass
        ok = self.mt5.initialize(self.path) if self.path else self.mt5.initialize()
        if not ok:
            return False
        a = self.mt5.account_info()
        if a is None:
            return False
        if login is not None and str(a.login) != str(login):
            raise SystemExit(f'after reconnecting MT5 is on account {a.login}, not {login}: stopping')
        self._names = {}
        return True

    # ---- symbols
    def name(self, sym):
        import os
        if sym not in self._names:
            forced = os.getenv('EA_SYMBOL_' + sym, '').strip()          # manual override, e.g. EA_SYMBOL_XAUUSD=GOLDm
            bases = XM_BASES.get(sym, [sym])
            cand = ([forced] if forced else []) + [b + x for b in bases for x in SUFFIXES]
            found = next((c for c in cand if self.mt5.symbol_info(c) is not None), None)
            if not found:
                allnames = [s_.name for s_ in (self.mt5.symbols_get() or [])]
                found = next((n for b in bases for n in sorted(allnames) if n.upper().startswith(b.upper())), None)
            if not found:
                raise RuntimeError(f'{sym}: symbol not found on this account (tried {cand[:6]}...)')
            self.mt5.symbol_select(found, True); self._names[sym] = found
        return self._names[sym]

    def logical(self, broker_name):
        for k, v in self._names.items():
            if v == broker_name:
                return k
        for k, v in XM_SYMBOLS.items():
            if v == broker_name:
                return k
        return broker_name.rstrip('#').replace('Cash', '')

    def spec(self, sym):
        """Lot limits and the money per tick per 1 lot in the ACCOUNT currency.
        2026-11-09: on the XM JPY accounts GOLD#'s trade_tick_value came back in USD (0.01 lot with a $65 stop was taken as
        65 JPY instead of ~10,300 JPY: lots 158x too big on the demo, the minimum-lot check passed on the live account).
        So the tick value is taken from MT5's own profit calculation (order_calc_profit, account currency) and the
        symbol_info value is used only when that calculation is not available."""
        name = self.name(sym); i = self.mt5.symbol_info(name)
        tv = i.trade_tick_value
        try:
            tk = self.mt5.symbol_info_tick(name); px = (tk.bid if tk else 0) or i.bid
            n = 1000                                            # 1000 ticks, so rounding of the profit does not matter
            pr = self.mt5.order_calc_profit(self.mt5.ORDER_TYPE_BUY, name, 1.0, px, px + n * i.trade_tick_size) if px else None
            if pr is not None and pr > 0:
                calc = pr / n
                if tv <= 0 or abs(calc / tv - 1) > 0.05:
                    logging.warning('%s: tick value %s from symbol_info, %s from order_calc_profit -> using %s', sym, tv, calc, calc)
                tv = calc
            else:
                raise RuntimeError(f'order_calc_profit gave {pr}')
        except Exception as ex:
            # 2026-11-21: no fall-back to symbol_info's tick value (that value was the 11/9 gold bug): no lot size, no order this bar
            raise RuntimeError(f'{sym}: 1 ティックの金額を MT5 の損益計算で確かめられないので、この足は注文しない（{ex}）')
        return SymbolSpec(i.volume_min, i.volume_step, i.volume_max, i.trade_tick_size, tv)

    # ---- data
    def bars(self, sym, days):
        mt5 = self.mt5
        to = pd.Timestamp.utcnow().tz_localize(None) + pd.Timedelta(days=1)
        r = mt5.copy_rates_range(self.name(sym), mt5.TIMEFRAME_M15, (to - pd.Timedelta(days=days)).to_pydatetime(), to.to_pydatetime())
        if r is None or len(r) < 10:
            raise RuntimeError(f'{sym}: no M15 history ({mt5.last_error()})')
        d = pd.DataFrame(r)
        d['t'] = pd.to_datetime(d.time, unit='s').astype('datetime64[us]')   # MT5 encodes server time as if UTC -> naive broker time; [us] like the research data (pandas 3 merges need equal units)
        d = d.rename(columns=dict(open='o', high='h', low='l', close='c'))[['t', 'o', 'h', 'l', 'c', 'spread']]
        return d.iloc[:-1].reset_index(drop=True)           # the last bar is still forming

    def weekly(self, sym, n=1300):
        """Last n closed W1 bars (t = week open, broker time), for the weekly Dow trend (J2). None when MT5 has none."""
        mt5 = self.mt5
        r = mt5.copy_rates_from_pos(self.name(sym), mt5.TIMEFRAME_W1, 0, n)
        if r is None or len(r) < 10:
            return None
        d = pd.DataFrame(r)
        d['t'] = pd.to_datetime(d.time, unit='s').astype('datetime64[us]')
        d = d.rename(columns=dict(open='o', high='h', low='l', close='c'))[['t', 'o', 'h', 'l', 'c']]
        return d.iloc[:-1].reset_index(drop=True)          # the last bar is still forming

    def server_now(self, sym='EURUSD'):
        tk = self.mt5.symbol_info_tick(self.name(sym))
        return pd.to_datetime(tk.time, unit='s') if tk else None

    def quote(self, sym):
        tk = self.mt5.symbol_info_tick(self.name(sym))
        return (tk.bid, tk.ask) if tk else (None, None)

    # ---- account / positions
    def account(self):
        a = self.mt5.account_info()
        if a is None:
            raise RuntimeError('MT5 との接続が切れています（account_info が空）')
        return dict(login=a.login, server=a.server, balance=a.balance, equity=a.equity, currency=a.currency,
                    margin_free=a.margin_free, trade_mode=a.trade_mode)

    def positions(self, magics=None, strict=False):
        """strict=True (2026-12-19): raise when MT5 could not give the list (positions_get() is None) instead of returning an empty
        list - the closed-trade sweep took a failed read on 2026-12-16 for 'everything closed' and dropped 6 open demo positions."""
        ps = self.mt5.positions_get()
        if ps is None and strict:
            raise RuntimeError(f'positions_get failed: {self.mt5.last_error()}')
        out = []
        for p in ps or []:
            if magics is not None and int(p.magic) not in magics:
                continue
            out.append(Position(int(p.ticket), self.logical(p.symbol), 1 if p.type == self.mt5.POSITION_TYPE_BUY else -1, p.volume,
                                p.price_open, p.sl, p.tp, int(p.magic), p.comment, pd.to_datetime(p.time, unit='s')))
        return out

    def deals_for(self, ticket):
        return list(self.mt5.history_deals_get(position=ticket) or [])

    # ---- orders
    def _send(self, req):
        mt5 = self.mt5
        info = mt5.symbol_info(req['symbol'])
        for mode in (int(getattr(info, 'filling_mode', 0) or 0), mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_RETURN):
            if mode not in (mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_RETURN):
                continue
            r = mt5.order_check({**req, 'type_filling': mode})
            if r is not None and r.retcode == 0:
                res = mt5.order_send({**req, 'type_filling': mode})
                if res is None or res.retcode != mt5.TRADE_RETCODE_DONE:
                    raise RuntimeError(f'order_send failed: {res} {mt5.last_error()}')
                return res
        raise RuntimeError(f'order_check rejected: {mt5.last_error()}')

    def _mid(self, pair):
        """Mid price of a currency pair on this account (a symbol that is not in the market watch is added first), None if there is none."""
        for nm in [pair + x for x in SUFFIXES]:
            tk = self.mt5.symbol_info_tick(nm)
            if not (tk and tk.bid > 0 and tk.ask > 0) and self.mt5.symbol_info(nm) is not None:
                try: self.mt5.symbol_select(nm, True)
                except Exception: continue
                tk = self.mt5.symbol_info_tick(nm)
            if tk and tk.bid > 0 and tk.ask > 0:
                return (tk.bid + tk.ask) / 2
        return None

    def _fx(self, cur, acc):
        """price of 1 unit of currency `cur` in the account currency from a live quote (USDJPY# etc.; 2026-12-27: else through USD), None if no pair."""
        if not cur or not acc:
            return None
        if cur == acc:
            return 1.0
        def direct(a, b):
            m = self._mid(a + b)
            if m: return m
            m = self._mid(b + a)
            return 1.0 / m if m else None
        r = direct(cur, acc)
        if r is None and 'USD' not in (cur, acc):
            x, y = direct(cur, 'USD'), direct('USD', acc); r = x * y if x and y else None
        return r

    def order_guard(self, sym, side, volume, price, sl, max_loss=None, equity_cap=None):
        """Last check before any order (EA and reservations), 2026-11-21 (after the 11/9 gold lot bug). Raises OrderBlocked with the
        reason when: the loss at the stop cannot be computed by MT5, two independent ways of computing it disagree (x0.67..x1.5) or the
        second one is not possible (no quote for the conversion),
        it is more than 1.5x the risk the sizing meant (+ 1 yen), more than GUARD_MAX_LOSS of the equity whatever the settings,
        or the margin is more than half of the free margin. Returns the checked loss (account currency).
        equity_cap: the share of the equity one order may lose at most (EA orders: GUARD_MAX_LOSS); None for the trader's own
        reservations, whose size the trader chose in the app (max loss in yen / fixed lots)."""
        mt5 = self.mt5; name = self.name(sym); i = mt5.symbol_info(name); a = mt5.account_info()
        otype = mt5.ORDER_TYPE_BUY if side == 1 else mt5.ORDER_TYPE_SELL
        pr = mt5.order_calc_profit(otype, name, float(volume), float(price), float(sl))
        if pr is None:
            raise OrderBlocked(f'損切りでの損失を MT5 で計算できない（{mt5.last_error()}）')
        loss = -float(pr)
        if loss <= 0:
            raise OrderBlocked(f'損切りの位置がおかしい（損切りで {pr:.0f} の利益になる）')
        fx = self._fx(str(getattr(i, 'currency_profit', '') or ''), str(a.currency))
        cs = float(getattr(i, 'trade_contract_size', 0) or 0)
        if fx is not None and cs > 0:
            loss2 = float(volume) * cs * abs(float(price) - float(sl)) * fx
            if loss2 <= 0 or not (0.67 <= loss / loss2 <= 1.5):
                raise OrderBlocked(f'損失の計算が 2 通りで合わない（MT5 {loss:,.0f} / 契約サイズから {loss2:,.0f} {a.currency}）')
        else:
            # 2026-12-27 (user): no second check = no order (before: only a log line, so a wrong MT5 profit figure could have passed)
            raise OrderBlocked(f'損失を 2 通りで確かめられない（{getattr(i, "currency_profit", "?")}/{a.currency} の相場か契約サイズが取れない）')
        if max_loss is not None and max_loss > 0 and loss > 1.5 * float(max_loss) + 1:
            raise OrderBlocked(f'損失 {loss:,.0f} がロット計算の想定 {max_loss:,.0f} の 1.5 倍を超える')
        if equity_cap and a.equity > 0 and loss > equity_cap * a.equity:
            raise OrderBlocked(f'損失 {loss:,.0f} が口座の {equity_cap * 100:g}%（{equity_cap * a.equity:,.0f}）を超える')
        mg = mt5.order_calc_margin(otype, name, float(volume), float(price))
        if mg is not None and a.margin_free > 0 and mg > 0.5 * a.margin_free:
            raise OrderBlocked(f'必要証拠金 {mg:,.0f} が余力 {a.margin_free:,.0f} の半分を超える')
        return loss

    def open(self, sym, side, volume, sl, tp, magic, comment, max_loss=None, equity_cap=GUARD_MAX_LOSS):
        mt5 = self.mt5; name = self.name(sym); bid, ask = self.quote(sym)
        self.order_guard(sym, side, volume, ask if side == 1 else bid, sl, max_loss, equity_cap)
        req = dict(action=mt5.TRADE_ACTION_DEAL, symbol=name, volume=float(volume), type=mt5.ORDER_TYPE_BUY if side == 1 else mt5.ORDER_TYPE_SELL,
                   price=ask if side == 1 else bid, sl=float(sl), tp=float(tp or 0), deviation=self.deviation, magic=int(magic),
                   comment=comment[:31], type_time=mt5.ORDER_TIME_GTC)
        res = self._send(req)
        return dict(ticket=int(res.order), price=res.price, volume=res.volume)

    def modify(self, pos: Position, sl=None, tp=None):
        mt5 = self.mt5; name = self.name(pos.symbol)
        info = mt5.symbol_info(name); dg = int(getattr(info, 'digits', 5) or 5)
        new_sl = round(float(pos.sl if sl is None else sl), dg); new_tp = round(float(pos.tp if tp is None else tp), dg)
        if new_sl == round(float(pos.sl or 0), dg) and new_tp == round(float(pos.tp or 0), dg):
            return                                  # same stop / target at the symbol's precision: nothing to send
        req = dict(action=mt5.TRADE_ACTION_SLTP, position=pos.ticket, symbol=name, sl=new_sl, tp=new_tp, magic=pos.magic)
        r = mt5.order_send(req)
        if r is not None and r.retcode == getattr(mt5, 'TRADE_RETCODE_NO_CHANGES', 10025):
            return                                  # MT5: "No changes" (the stop is already there) -- not an error
        if r is None or r.retcode != mt5.TRADE_RETCODE_DONE:
            raise RuntimeError(f'modify failed: {r} {mt5.last_error()}')

    def close(self, pos: Position, comment='close'):
        mt5 = self.mt5; bid, ask = self.quote(pos.symbol)
        req = dict(action=mt5.TRADE_ACTION_DEAL, symbol=self.name(pos.symbol), volume=float(pos.volume), position=pos.ticket,
                   type=mt5.ORDER_TYPE_SELL if pos.side == 1 else mt5.ORDER_TYPE_BUY, price=bid if pos.side == 1 else ask,
                   deviation=self.deviation, magic=pos.magic, comment=comment[:31], type_time=mt5.ORDER_TIME_GTC)
        return self._send(req)


class OrderBlocked(RuntimeError):
    """The last check before an order refused it (the order is not sent)."""


@dataclass
class PaperBroker:
    """Simulated account. Feed bars with set_bars(); call on_bar(sym, bar) to process stops / targets of a new bar."""
    balance: float = 300000.0
    specs: dict = field(default_factory=dict)
    data: dict = field(default_factory=dict)
    now: pd.Timestamp = None
    _pos: list = field(default_factory=list)
    closed: list = field(default_factory=list)
    _ticket: int = 1000

    def spec(self, sym):
        return self.specs.get(sym) or SymbolSpec(0.01, 0.01, 100.0, 0.01, 1.0)

    def set_bars(self, sym, df):
        self.data[sym] = df

    def bars(self, sym, days):
        d = self.data[sym]; d = d[d.t + pd.Timedelta(minutes=15) <= self.now]
        return d[d.t >= self.now - pd.Timedelta(days=days)].reset_index(drop=True)

    def weekly(self, sym, n=1300):
        d = self.data[sym].set_index('t')
        w = d[d.index + pd.Timedelta(minutes=15) <= self.now].resample('W-MON', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last')).dropna()
        w = w[w.index + pd.Timedelta(days=7) <= self.now]
        return w.reset_index().tail(n).reset_index(drop=True)

    def server_now(self, sym='EURUSD'):
        return self.now

    def last_close(self, sym):
        return self.bars(sym, 2).c.iat[-1]

    def quote(self, sym):
        c = self.last_close(sym); return c, c

    def account(self):
        eq = self.balance + sum(self._pnl(p, self.last_close(p.symbol)) for p in self._pos)
        return dict(login=0, server='paper', balance=self.balance, equity=eq, currency='JPY', margin_free=eq, trade_mode=0)

    def _pnl(self, p, px):
        s = self.spec(p.symbol)
        return p.side * (px - p.price_open) / s.tick_size * s.tick_value * p.volume

    def positions(self, magics=None, strict=False):
        return [p for p in self._pos if magics is None or p.magic in magics]

    def open(self, sym, side, volume, sl, tp, magic, comment, price=None, max_loss=None, equity_cap=None):
        px = self.last_close(sym) if price is None else price
        self._ticket += 1
        self._pos.append(Position(self._ticket, sym, side, volume, px, sl, tp or 0.0, magic, comment, self.now))
        return dict(ticket=self._ticket, price=px, volume=volume)

    def modify(self, pos, sl=None, tp=None):
        if sl is not None: pos.sl = sl
        if tp is not None: pos.tp = tp

    def close(self, pos, comment='close', price=None):
        px = self.last_close(pos.symbol) if price is None else price
        self._finish(pos, px, comment)

    def _finish(self, pos, px, why):
        self.balance += self._pnl(pos, px)
        self._pos = [p for p in self._pos if p.ticket != pos.ticket]
        self.closed.append(dict(ticket=pos.ticket, symbol=pos.symbol, side=pos.side, volume=pos.volume, open=pos.price_open, close=px,
                                magic=pos.magic, comment=pos.comment, open_t=pos.time, close_t=self.now, why=why))

    def on_bar(self, sym, bar):
        """Stops / targets on a newly closed bar (stop first). Positions opened at this bar's open are included."""
        for p in [p for p in self._pos if p.symbol == sym]:
            if p.sl and ((bar.l <= p.sl) if p.side == 1 else (bar.h >= p.sl)):
                self._finish(p, p.sl, 'sl')
            elif p.tp and ((bar.h >= p.tp) if p.side == 1 else (bar.l <= p.tp)):
                self._finish(p, p.tp, 'tp')
