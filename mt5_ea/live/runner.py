"""Live EA runner (2026-10-24): one process per MT5 terminal (demo account / live account).

Every closed M15 bar (checked every few seconds):
  1. per symbol: last WINDOW days of M15 bars -> research price space -> Frames (+ Env)
  2. per enabled EA of that symbol: run the research-identical logic -> simulated open positions + pending entries
  3. reconcile with the MT5 positions of that EA (magic number):
       - simulated position still open  -> move the broker stop to the simulated stop (only ever tightening)
       - simulated position closed (time / signal exit) but still open at the broker -> close at market
       - pending entry on the last closed bar -> new order (mode 'auto') or notification only (mode 'signal')
  4. heartbeat + config from the app (GAS) every few minutes; trade records via the outbox
RSI(2) (daily EAs) is only evaluated in the slot just before the session close (23:45-23:55 broker time).
Missed bars (PC off) are never traded afterwards: only signals on the last closed bar become orders - except (2026-12-19) a
simulated position that shows up without ever having been a `pending` entry here (its bar's calculation failed - timeout,
broken worker pool - or the EA only knows the signal a bar or two later): it is entered late if at most LATE_MAX_HOURS old,
not trailing yet and the price is still within LATE_MAX_R of the simulated entry.
Config (EA_Config from the app, cached in live_config.json): running, base_risk, lot_mode ('risk' / 'min' = always the minimum
lot, 2026-10-25), per EA mode ('auto'/'signal'/'off'), weight.
"""
import json
import logging
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import gas, sizing
from . import reservations as RV
from .broker import OrderBlocked
from .core import Frames, from_space, to_space
from .env import Env
from .registry import ADOPTED, BY_KEY

HERE = Path(__file__).resolve().parent
STATE_F = Path(os.getenv('EA_STATE_FILE', HERE / 'live_state.json'))
CONFIG_F = Path(os.getenv('EA_CONFIG_FILE', HERE / 'live_config.json'))
ACCOUNT_KIND = os.getenv('EA_ACCOUNT_KIND', 'demo')          # demo | live
MAGIC_BASE = 770000
MAGIC = {e.key: MAGIC_BASE + i for i, e in enumerate(ADOPTED)}
KEY_OF = {v: k for k, v in MAGIC.items()}
DAILY = {'M@US30', 'M@US500'}
TP_R = {'DS@JP225': 2.0, 'DS@US500': 2.0}                  # fixed 2R targets (broker-side TP), only for entries before TP_UNTIL
TP_UNTIL = {'DS@JP225': pd.Timestamp('2026-11-04 00:00'), 'DS@US500': pd.Timestamp('2026-11-04 00:00')}   # eas/ds.py CUTOVER: H1 trail after it
JST = 'Asia/Tokyo'; SERVER_TZ = 'Europe/Athens'
# 2026-12-19 (user): a signal lost to a failed calculation may be entered late if the price has hardly moved; if it ran, skip it
LATE_MAX_R = 0.25           # |live price - simulated entry| at most this share of the simulated risk
LATE_MAX_HOURS = 6          # and the simulated entry at most this old
CLOSE_WAIT_SEC = 3 * 86400  # a ticket missing from MT5 without a closing deal: keep it (managed) and look again for up to 3 days

DEFAULT_CONFIG = dict(running=False, base_risk=0.01, eas={e.key: dict(mode='off', weight=e.weight) for e in ADOPTED})


def compute_symbol(sym, m, warm, keys, w1=None):
    """EA logic for one symbol (pure calculation, no broker access): returns {key: result}. Runs in a worker process."""
    start = m.t.iat[0] + pd.Timedelta(days=warm)
    F = Frames(m, start, h_days=warm, m_days=warm)
    F.W1 = w1                                         # broker W1 bars in price space (None if not needed / missing)
    env, out = None, {}
    for key in keys:
        if env is None and key not in DAILY:
            env = Env(F.m15_all)
        out[key] = BY_KEY[key].run(F, env)
    return out


_POOL = None


def _pool():
    """Worker processes for the per-symbol calculation (EA_WORKERS, default: CPU cores - 1, at most 4; 1 = no pool).
    At most 4 by default (2026-11-08): the demo and live terminals each run a pool, and each worker holds years of M15 bars,
    so 8 + 8 workers ran the PC out of memory ('Unable to allocate').
    2026-11-20: no max_tasks_per_child any more. On Python 3.11 a worker leaving after its 20th job can leave a queued job with
    nobody to run it: with 14 symbols on 2 workers that was every 3rd bar (every 45 minutes), always the last job (BTCUSD),
    reproduced in a plain test. Instead the pool is closed cleanly at the end of every step (_close_pool), which also gives
    the memory back; a new step starts fresh workers (a few seconds)."""
    global _POOL
    n = int(os.getenv('EA_WORKERS') or max(1, min(4, (os.cpu_count() or 2) - 1)))
    if n <= 1:
        return None
    if _POOL is None:
        from concurrent.futures import ProcessPoolExecutor
        _POOL = ProcessPoolExecutor(max_workers=n)
    return _POOL


def _close_pool():
    """End of a step: let the workers finish and exit (every job is done by then), so memory goes back to the PC."""
    global _POOL
    if _POOL is not None:
        try:
            _POOL.shutdown(wait=True)
        except Exception:
            pass
    _POOL = None


SYMBOL_TIMEOUT = 600                   # seconds to wait for one symbol's result (2026-11-19: per symbol again)


def _reset_pool():
    """Drop the worker processes (after running out of memory, a stuck job or a broken pool): the next step starts fresh ones."""
    global _POOL
    if _POOL is not None:
        procs = list(getattr(_POOL, '_processes', {}).values())    # a stuck worker never ends by itself: end it (2026-11-19)
        try:
            _POOL.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
        for pr in procs:
            try:
                pr.terminate()
            except Exception:
                pass
    _POOL = None


def _err_text(ex):
    """Readable error text: some errors (a timeout) have no message of their own."""
    from concurrent.futures import TimeoutError as FutTimeout
    if isinstance(ex, (FutTimeout, TimeoutError)):
        return '計算が時間内に終わらなかった（計算役を作り直して、次の足でやり直す）'
    if isinstance(ex, MemoryError):
        return f'PC のメモリ不足（次の足でやり直す）: {ex}'
    return str(ex) or type(ex).__name__


def _needs_reset(ex):
    from concurrent.futures import TimeoutError as FutTimeout
    from concurrent.futures.process import BrokenProcessPool
    return isinstance(ex, (MemoryError, FutTimeout, TimeoutError, BrokenProcessPool)) or 'Unable to allocate' in str(ex)


def to_jst(t):
    return pd.Timestamp(t).tz_localize(SERVER_TZ, ambiguous=True, nonexistent='shift_forward').tz_convert(JST).strftime('%Y-%m-%d %H:%M+09:00')


def load_json(p, default):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except Exception:
        return default


def save_json(p, x):
    tmp = Path(str(p) + '.tmp'); tmp.write_text(json.dumps(x, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    for i in range(20):                       # Windows: the rename fails while another process has the file open for a moment
        try: tmp.replace(p); return
        except PermissionError:
            if i == 19: raise
            time.sleep(0.05)


class Runner:
    def __init__(self, broker, notify=None, account_kind=ACCOUNT_KIND, state_file=STATE_F, config_file=CONFIG_F):
        self.b = broker; self.notify = notify or (lambda kind, text: logging.info('[%s] %s', kind, text))
        self.kind = account_kind; self.state_file = state_file; self.config_file = config_file
        self.state = load_json(state_file, dict(peak=0.0, tickets={}, done_signals=[], last_bar={}))
        self.config = load_json(config_file, DEFAULT_CONFIG)

    # ------------------------------------------------------------------ config / state
    def ea_cfg(self, key):
        c = self.config.get('eas', {}).get(key, {})
        mode = c.get('mode', 'off') if c.get('on', True) else 'off'          # app: symbol switched off = EA off for it
        return dict(mode=mode, weight=float(c.get('weight', BY_KEY[key].weight)))

    def set_config(self, cfg):
        if cfg:
            if self.state.get('tg_stop'):                       # Telegram stop not yet written to the app: keep it stopped
                cfg = dict(cfg, running=False)
            self.config = cfg; save_json(self.config_file, cfg)

    def emergency_stop(self):
        """Telegram /stop: no new orders from now on (positions keep their server-side stops). Also written to the app."""
        self.config = dict(self.config, running=False); self.state['tg_stop'] = True
        save_json(self.config_file, self.config); self.save()
        self._push_stop()

    def _push_stop(self):
        try:
            r = gas.call('eaStop', dict(account=self.kind))
            if isinstance(r, dict) and r.get('success'):
                self.state['tg_stop'] = False; self.save()
        except Exception as ex:
            logging.warning('eaStop failed (will retry): %s', ex)

    def save(self):
        self.state['done_signals'] = self.state['done_signals'][-500:]
        save_json(self.state_file, self.state)

    # ------------------------------------------------------------------ one step
    def step(self):
        """Run every symbol whose last closed M15 bar is new. Returns a short report."""
        acct = self.b.account(); eq = float(acct['equity'])
        self.state['peak'] = max(float(self.state.get('peak') or 0), eq)
        report = []
        by_sym = {}
        for e in ADOPTED:
            if self.ea_cfg(e.key)['mode'] != 'off' or self._live_positions(e.key):
                by_sym.setdefault(e.symbol, []).append(e)
        jobs = []
        for sym, eas in by_sym.items():
            try:
                job = self._prepare_symbol(sym, eas)
                if job:
                    jobs.append(job)
            except Exception as ex:
                self._symbol_error(sym, ex)
        pool = _pool() if len(jobs) > 1 else None
        futs = {}; reset = False
        if pool:
            try:
                futs = {j['sym']: pool.submit(compute_symbol, j['sym'], j['m'], j['warm'], j['keys'], j.get('w1')) for j in jobs}
            except Exception as ex:                       # pool broken: fall back to one by one
                logging.warning('process pool unavailable (%s): computing one by one', ex)
                global _POOL
                _POOL = None; futs = {}
        # 2026-11-19: up to 10 minutes per symbol as before (a step-wide 10 minutes was too short with 2 workers: a normal step takes
        # about 4 minutes and a heavy one more). After the first timeout (a stuck worker) only the results already finished are taken
        # and the rest retry on the next bar with fresh workers - one stuck worker used to hold the EA for 40-50 minutes, symbol after symbol.
        for j in jobs:
            try:
                if j['sym'] in futs:
                    if reset and not futs[j['sym']].done():
                        logging.warning('%s: skipped this bar (calculation workers are being restarted)', j['sym']); continue
                    res = futs[j['sym']].result(timeout=SYMBOL_TIMEOUT)
                else:
                    res = compute_symbol(j['sym'], j['m'], j['warm'], j['keys'], j.get('w1'))
                report += self._finish_symbol(j, res, eq)
            except Exception as ex:
                self._symbol_error(j['sym'], ex)
                if _needs_reset(ex):
                    reset = True
        if reset:
            _reset_pool()
        else:
            _close_pool()
        try:
            report += self._step_reservations(eq)
        except Exception as ex:
            logging.exception('reservations step failed')
            gas.enqueue('eaLog', dict(account=self.kind, level='error', message=f'reservations: {ex}'[:500]))
        self.save()
        return report

    # ------------------------------------------------------------------ reservation entries (予約)
    def refresh_reservations(self):
        """Read the waiting reservations of this account right before the bar closes (cheap GET)."""
        try:
            r = gas.call('eaResList', dict(account=self.kind, res_kinds=1))   # res_kinds: this PC knows signal-only reservations
            if isinstance(r, dict) and isinstance(r.get('reservations'), list):
                self.state['reservations'] = r['reservations']
        except Exception as ex:
            logging.warning('reservation list failed: %s', ex)

    def _step_reservations(self, eq):
        out = []
        done = self.state.setdefault('res_done', [])
        last_seen = self.state.setdefault('res_last', {})
        for r in self.state.get('reservations') or []:
            rid = str(r.get('ResID') or '')
            if not rid or rid in done or str(r.get('Account') or 'demo') != self.kind or str(r.get('Status')) != 'WAIT':
                continue
            sym = RV.logical_symbol(r['Symbol']); side = 1 if str(r['Direction']).upper() == 'BUY' else -1
            m15 = self.b.bars(sym, 20)[['t', 'o', 'h', 'l', 'c']]           # 20 days: enough H1 bars for the H1 MA200 stop
            frame = RV.h1_bars(m15) if str(r.get('Trigger')).upper() == 'H1' else m15
            if not len(frame):
                continue
            lt = str(frame.t.iat[-1])
            if last_seen.get(rid) == lt:                     # this bar of the trigger frame was already checked
                continue
            last_seen[rid] = lt
            hit = RV.trigger_on_last(frame, side, RV.to_server(r.get('CreatedAt')))
            if hit:
                hit['mas'] = RV.mas(m15)
                out += self._enter_res(r, rid, sym, side, hit, eq)
        live_ids = {str(r.get('ResID')) for r in self.state.get('reservations') or []}
        self.state['res_last'] = {k: v for k, v in last_seen.items() if k in live_ids}
        self.state['res_done'] = done[-200:]
        return out

    def _enter_res(self, r, rid, sym, side, hit, eq):
        key = 'RES:' + rid; side_j = '買い' if side == 1 else '売り'
        bid, ask = self.b.quote(sym); px = ask if side == 1 else bid
        sl, sl_note = RV.stop_for(str(r.get('SLMode') or ''), side, px, hit, r.get('SLPrice'))
        if side * (px - sl) <= 0:
            self.notify('error', f'予約 {sym} {side_j}: 損切り {sl:.5g} が今の値段 {px:.5g} の逆側なので見送り（予約は残す）')
            return [f'{key} skip: stop on the wrong side']
        tp = float(r['TPPrice']) if str(r.get('TPPrice') or '').strip() else None
        if tp is not None and side * (tp - px) <= 0:
            tp = None
        if str(r.get('Kind') or '').upper() == 'SIGNAL':            # シグナルのみ (2026-10-25): Telegram once, no order, the reservation ends
            tp_t = f' 利確 {tp:.5g}' if tp is not None else ''
            self.notify('res_signal', f'予約のシグナル（シグナルのみ）{sym} {side_j} {px:.5g} 損切りの目安 {sl:.5g}{tp_t}（{r.get("Trigger")}{sl_note}）'
                                      + (f' メモ: {r.get("Note")}' if r.get('Note') else ''))
            gas.enqueue('eaSignal', dict(account=self.kind, ea=key, source='RES', symbol=sym, side=side, signal_time=to_jst(hit['t']), price=px,
                                         sl=sl, tp=tp or '', status='シグナルのみ（予約）', reason=f"予約 {r.get('Trigger')} シグナル"))
            self.state['res_done'].append(rid)
            gas.enqueue('eaResFilled', dict(account=self.kind, res_id=rid, trade_id='', status='SIGNALED'))
            return [f'{key} signal sent (signal-only reservation)']
        lots, money, note = RV.lots_for_res(self.b.spec(sym), eq, str(r.get('LotMode') or 'pct'), r.get('LotValue') or 0.5, abs(px - sl))
        rec = dict(account=self.kind, ea=key, source='RES', symbol=sym, side=side, signal_time=to_jst(hit['t']), price=px, spread=(ask - bid) if (ask and bid) else '', sl=sl, tp=tp or '',
                   lots=lots, risk_jpy=round(money), mult=1, weight=1, note=note + sl_note, reason=f"予約 {r.get('Trigger')} エントリー")
        if not self.config.get('running', False) or lots <= 0:
            why = '全体停止中' if not self.config.get('running', False) else note
            self.notify('signal', f'予約のシグナル {sym} {side_j} {px:.5g}（{why}・予約は残す）')
            gas.enqueue('eaSignal', dict(rec, status=why))
            return [f'{key} signal only ({why})']
        try:
            o = self.b.open(sym, side, lots, sl, tp, RV.RES_MAGIC, f'RES {rid}'[:31], max_loss=money, equity_cap=None)   # the trader chose the size
        except OrderBlocked as ex:
            return self._blocked(key, sym, side, lots, ex, rec)
        self.state['tickets'][str(o['ticket'])] = dict(key=key, sim_t='', side=side, entry=o['price'], sl0=sl, lots=o['volume'],
                                                         opened=str(self.b.server_now(sym)), risk_jpy=money, res=rid, sym=sym, tp=tp or 0)
        self.state['res_done'].append(rid)
        self.notify('entry', f'予約エントリー {sym} {side_j} {o["price"]:.5g} {o["volume"]}lot 損切り {sl:.5g}（{note}）')
        gas.enqueue('eaTradeOpen', dict(rec, ticket=o['ticket'], fill=o['price'], lots=o['volume'], entry_time=to_jst(self.b.server_now(sym) or hit['t'])))
        gas.enqueue('eaResFilled', dict(account=self.kind, res_id=rid, trade_id=f'{self.kind}:{o["ticket"]}'))
        self._chart(o['ticket'], 'entry')
        return [f'{key} open {o["ticket"]} {side_j} {o["volume"]} @ {o["price"]}']

    def _live_positions(self, key):
        return [p for p in self.b.positions({MAGIC[key]})]

    def _symbol_error(self, sym, ex):
        logging.error('%s step failed: %s', sym, ex, exc_info=ex)
        msg = _err_text(ex)
        self.notify('error', f'EA {sym}: {msg}')
        gas.enqueue('eaLog', dict(account=self.kind, level='error', message=f'{sym}: {type(ex).__name__}: {msg}'[:500]))

    def _prepare_symbol(self, sym, eas):
        """Broker side before the calculation: bars, which EAs run now. None = nothing new for this symbol."""
        days = max(e.window_days for e in eas); warm = max(e.warm_days for e in eas)
        bars = self.b.bars(sym, days)
        if len(bars) < 1000:
            raise RuntimeError(f'only {len(bars)} M15 bars')
        last_t = str(bars.t.iat[-1])
        now = self.b.server_now(sym) or (bars.t.iat[-1] + pd.Timedelta(minutes=15))
        in_daily_slot = now.hour == 23 and 45 <= now.minute <= 55
        new_bar = self.state['last_bar'].get(sym) != last_t
        daily_todo = in_daily_slot and any(e.key in DAILY and self.state.get('daily_done', {}).get(e.key) != str(now.date()) for e in eas)
        if not new_bar and not daily_todo:
            return None
        self.state['last_bar'][sym] = last_t
        run = [e for e in eas if not (e.key in DAILY and (not in_daily_slot or self.state.get('daily_done', {}).get(e.key) == str(now.date())))]
        if not run:
            return None
        m = bars[['t', 'o', 'h', 'l', 'c']].copy()
        m['t'] = m.t.astype('datetime64[us]')               # one time unit everywhere (MT5 gives seconds)
        for z in 'ohlc':
            m[z] = to_space(sym, m[z].to_numpy())
        w1 = None
        if any(e.weekly for e in run):
            try:
                w1 = self.b.weekly(sym)
            except Exception as ex:                          # no weekly bars: those EAs skip new entries this cycle
                logging.warning('%s: no W1 bars (%s)', sym, ex); w1 = None
            if w1 is not None:
                w1 = w1.copy()
                for z in 'ohlc':
                    w1[z] = to_space(sym, w1[z].to_numpy())
        return dict(sym=sym, m=m, warm=warm, keys=[e.key for e in run], now=now, w1=w1, last_t=last_t,
                    days_list=sorted(set(pd.to_datetime(bars.t).dt.normalize())))

    def _finish_symbol(self, j, res, eq):
        """Broker side after the calculation: orders / stops for each EA of the symbol, in registry order."""
        out = []
        bars = pd.Series(pd.to_datetime(j['m'].t))
        for key in j['keys']:
            out += self._reconcile(BY_KEY[key], res[key], j['sym'], eq, j['days_list'], j['now'], bars=bars)
            if key in DAILY:
                self.state.setdefault('daily_done', {})[key] = str(j['now'].date())
        return out

    # ------------------------------------------------------------------ reconcile one EA
    def _reconcile(self, e, res, sym, eq, days_list, now, bars=None):
        key = e.key; cfg = self.ea_cfg(key); out = []
        live = self._live_positions(key)
        sim_open = {(str(pd.Timestamp(p['t'])), int(p['side'])): p for p in res['open'] if 't' in p}
        tickets = self.state['tickets']
        for pos in live:
            info = tickets.get(str(pos.ticket))
            if not info:
                info = self._adopt(key, pos, res, sym)       # 2026-12-19: our magic but dropped from the state -> take it back
                if not info:
                    continue                                # not matched to a simulated trade: leave it alone (broker stop stays)
                out.append(f'{key} adopted {pos.ticket}')
            sp = sim_open.get((info['sim_t'], pos.side))
            if sp is None:
                closed = res['trades']
                hit = None
                if len(closed):
                    c2 = closed[(pd.to_datetime(closed.t) == pd.Timestamp(info['sim_t'])) & (closed.side == pos.side)]
                    hit = c2.iloc[0] if len(c2) else None
                if hit is not None and hit.get('why') not in ('stop', 'target'):
                    self.b.close(pos, f'{key} exit'); out.append(f'{key} close {pos.ticket} ({hit.get("why")})')
                    self.notify('exit', f'EA 決済 {key} {"買い" if pos.side == 1 else "売り"} #{pos.ticket}（{hit.get("why")}）')
                continue
            new_sl = float(from_space(sym, sp['sl']))
            if (pos.side == 1 and new_sl > pos.sl + 1e-12) or (pos.side == -1 and (pos.sl == 0 or new_sl < pos.sl - 1e-12)):
                self.b.modify(pos, sl=new_sl); out.append(f'{key} sl {pos.ticket} -> {new_sl:.5g}')
        # new entries (never for an EA in mode 'off': it is only computed to keep managing its open positions)
        for p in ([] if cfg['mode'] == 'off' else res['pending']):
            sig = f"{key}|{p['signal_t']}|{p['side']}"
            if sig in self.state['done_signals'] or not e.entry_ok(p['signal_t']):
                continue
            self.state['done_signals'].append(sig)
            out += self._enter(e, cfg, p, sym, eq, days_list, now)
        if bars is not None:
            out += self._late_entries(e, cfg, res, sym, eq, days_list, now, bars)
        return out

    def _adopt(self, key, pos, res, sym):
        """A position with this EA's magic that the state no longer knows (e.g. the 2026-12-16 sweep that took a failed position read
        for 'closed'): match it to the simulated trade of the same side whose entry bar is closest to the position's open time
        (within 20 minutes), record it again and tell the app it is open. None if nothing matches."""
        used = {i.get('sim_t') for i in self.state['tickets'].values() if i.get('key') == key}
        cands = [p for p in res['open'] if 't' in p]
        tr = res['trades']
        if isinstance(tr, pd.DataFrame) and len(tr) and 't' in tr:
            cands += [dict(r) for _, r in tr.iterrows()]
        best = None
        for p in cands:
            if int(p['side']) != pos.side or str(pd.Timestamp(p['t'])) in used:
                continue
            d = abs((pd.Timestamp(pos.time) - pd.Timestamp(p['t'])).total_seconds())
            if d <= 20 * 60 and (best is None or d < best[0]):
                best = (d, p)
        if best is None:
            return None
        p = best[1]
        sl0 = p.get('sl0', p.get('sl'))
        info = dict(key=key, sim_t=str(pd.Timestamp(p['t'])), side=pos.side, entry=pos.price_open,
                    sl0=float(from_space(sym, [sl0])[0]) if sl0 is not None else pos.sl, lots=pos.volume, opened=str(pos.time),
                    risk_jpy=0, sym=sym, tp=pos.tp or 0, adopted=True)        # risk 0: the app works R out from its own RiskJPY
        self.state['tickets'][str(pos.ticket)] = info
        logging.warning('%s: adopted position %s again (simulated entry %s)', key, pos.ticket, info['sim_t'])
        gas.enqueue('eaTradeOpen', dict(account=self.kind, ticket=pos.ticket, ea=key, symbol=sym, side=pos.side, reopen=1))
        return info

    def _late_entries(self, e, cfg, res, sym, eq, days_list, now, bars):
        """Simulated positions that are new since this EA's last calculation and were never a `pending` entry here - the bar's
        calculation failed, or the EA only knows the signal a bar or two after its entry bar (2026-12-19: 1 of 6 recent DW@EURUSD
        trades). Enter one late only if it is at most LATE_MAX_HOURS old, not trailing yet and the price is within LATE_MAX_R of
        the simulated entry (user 2026-12-19: a big move since the signal -> no entry). The first calculation only records."""
        key = e.key; out = []
        seen_all = self.state.setdefault('sim_seen', {})
        cur = sorted({f"{pd.Timestamp(p['t'])}|{int(p['side'])}" for p in res['open'] if 't' in p})
        seen = seen_all.get(key); seen_all[key] = cur
        if seen is None or cfg['mode'] == 'off' or key in DAILY:
            return out
        seen = set(seen); done = self.state['done_signals']
        used = {i.get('sim_t') for i in self.state['tickets'].values() if i.get('key') == key}
        pend = {(str(pd.Timestamp(p.get('t', p['signal_t']))), int(p['side'])) for p in res['pending']}
        for p in res['open']:
            if 't' not in p or 'entry' not in p or 'sl' not in p:
                continue
            st = pd.Timestamp(p['t']); s = int(p['side'])
            if f'{st}|{s}' in seen or str(st) in used or (str(st), s) in pend or p.get('trail'):
                continue
            if now - st > pd.Timedelta(hours=LATE_MAX_HOURS):
                continue
            before = bars[bars < st]
            sigs = [f'{key}|{st}|{s}'] + ([f'{key}|{before.iat[-1]}|{s}'] if len(before) else [])   # signal bar = t or the bar before
            if any(x in done for x in sigs):
                continue
            signal_t = pd.Timestamp(p.get('signal_t', before.iat[-1] if len(before) else st))
            if not e.entry_ok(signal_t):
                continue
            done.append(sigs[-1])
            bid, ask = self.b.quote(sym)
            x = float(to_space(sym, [ask if s == 1 else bid])[0])
            risk = s * (float(p['entry']) - float(p.get('sl0', p['sl'])))
            moved = s * (x - float(p['entry'])) / risk if risk > 0 else 9.0
            side_j = '買い' if s == 1 else '売り'
            if abs(moved) > LATE_MAX_R or s * (x - float(p['sl'])) <= 0:
                msg = f'EA 遅れエントリー見送り {key} {side_j}：入りそびれたシグナル（{st:%m-%d %H:%M}）。価格がシミュレーションの入りから {moved:+.2f}R 動いている'
                self.notify('signal', msg); gas.enqueue('eaLog', dict(account=self.kind, level='signal', ea=key, message=msg[:500]))
                out.append(f'{key} late skip ({moved:+.2f}R)'); continue
            q = dict(signal_t=signal_t, side=s, sl=p['sl'], t=st, tag=(str(p.get('tag', '')) + ' late').strip())
            gas.enqueue('eaLog', dict(account=self.kind, level='signal', ea=key, message=f'遅れエントリー {key} {side_j}（入りそびれたシグナル {st:%m-%d %H:%M}、{moved:+.2f}R）'))
            out += self._enter(e, cfg, q, sym, eq, days_list, now)
        return out

    def _enter(self, e, cfg, p, sym, eq, days_list, now):
        key, s = e.key, int(p['side'])
        bid, ask = self.b.quote(sym)
        px = ask if s == 1 else bid
        x = float(to_space(sym, [px])[0])
        if 'ref' in p:                                      # engine style: stop = ref -/+ buffer, min risk
            sl_x = p['ref'] - s * p['buf']
            if s * (x - sl_x) <= 0:
                self.notify('signal', f'EA 見送り {key}: 損切りが逆側'); return [f'{key} skip: stop on the wrong side']
            if s * (x - sl_x) < p.get('min_risk', 0):
                sl_x = x - s * p['min_risk']
        else:                                               # RSI(2) / engine_m15: stop given
            sl_x = p.get('sl', p.get('sl0'))
        sl = float(from_space(sym, [sl_x])[0]); dist = abs(px - sl)
        tp = None
        if key in TP_R and pd.Timestamp(p['signal_t']) < TP_UNTIL.get(key, pd.Timestamp.max):
            tp = float(from_space(sym, [x + s * TP_R[key] * abs(x - sl_x)])[0])
        tdm = sizing.trading_day_of_month(days_list, p['signal_t'])
        mult = sizing.calendar_mult(sym, s, p['signal_t'], tdm)
        lots, money, note = sizing.lots_for(self.b.spec(sym), eq, float(self.state['peak']), float(self.config.get('base_risk', 0.01)), mult, cfg['weight'], dist,
                                          dd_half=self.config.get('dd_half', True) is not False, min_lot=self.config.get('lot_mode') == 'min')
        side_j = '買い' if s == 1 else '売り'
        rec = dict(account=self.kind, ea=key, symbol=sym, side=s, signal_time=to_jst(p['signal_t']), price=px, spread=(ask - bid) if (ask and bid) else '', sl=sl, tp=tp or '',
                   lots=lots, risk_jpy=round(money), mult=mult, weight=cfg['weight'], note=note, reason=p.get('tag', ''))
        if cfg['mode'] == 'signal' or not self.config.get('running', False) or lots <= 0:
            why = 'シグナルのみ' if cfg['mode'] == 'signal' else ('全体停止中' if not self.config.get('running') else note)
            # 2026-12-05 (user read a gold signal as an entry): say plainly that no order was sent and why
            import re as _re
            m_ = _re.match(r'skip: min lot risk ([\d.]+%) > ([\d.]+%)', str(why))
            why_j = (f'見送り：最小ロットでも損失が口座の {m_.group(1)}（上限 {m_.group(2)}）' if m_ else
                     'この口座はシグナルのみの設定' if why == 'シグナルのみ' else '全体停止中' if why == '全体停止中' else why)
            self.notify('signal', f'📢 EA シグナル（注文なし）[{self.kind}] {key} {side_j} {px:.5g} 損切り {sl:.5g}\n理由：{why_j}')
            gas.enqueue('eaSignal', dict(rec, status=why))
            return [f'{key} signal only ({why})']
        try:
            r = self.b.open(sym, s, lots, sl, tp, MAGIC[key], f'{key}', max_loss=money)
        except OrderBlocked as ex:
            return self._blocked(key, sym, s, lots, ex, rec)
        sim_t = p['t'] if 't' in p else pd.Timestamp(p['signal_t']) + pd.Timedelta(minutes=15)
        self.state['tickets'][str(r['ticket'])] = dict(key=key, sim_t=str(pd.Timestamp(sim_t)), side=s, entry=r['price'], sl0=sl, lots=r['volume'],
                                                         opened=str(now), risk_jpy=money, sym=sym, tp=tp or 0)
        self.notify('entry', f'EA エントリー {key} {side_j} {r["price"]:.5g} {r["volume"]}lot 損切り {sl:.5g}（{note}）')
        gas.enqueue('eaTradeOpen', dict(rec, ticket=r['ticket'], fill=r['price'], lots=r['volume'], entry_time=to_jst(now)))
        self._chart(r['ticket'], 'entry')
        return [f'{key} open {r["ticket"]} {side_j} {r["volume"]} @ {r["price"]}']

    def _blocked(self, key, sym, side, lots, ex, rec):
        """The last check before the order refused it (broker.order_guard): nothing is sent, Telegram + EA_Log say why."""
        msg = f'注文を止めました {key} {sym} {"買い" if side == 1 else "売り"} {lots} lot：{ex}'
        logging.error(msg); self.notify('error', msg)
        gas.enqueue('eaLog', dict(account=self.kind, level='error', ea=key, message=msg[:500]))
        gas.enqueue('eaSignal', dict(rec, status=f'注文を止めた：{ex}'[:200]))
        return [f'{key} blocked: {ex}']

    # ------------------------------------------------------------------ trade chart images (entry / exit)
    def _chart(self, ticket, kind, exit_px=None, exit_time=None, R=None):
        """Draw the entry / exit chart and queue it for GAS. Only when GAS takes images; never raises (trading goes on)."""
        if not self.state.get('img_ok'):
            return
        try:
            import base64
            from . import tradechart
            info = self.state['tickets'].get(str(ticket)) or {}
            sym = info.get('sym')
            if not sym:
                return
            opened = pd.Timestamp(info.get('opened'))
            now = pd.Timestamp(exit_time) if exit_time is not None else (self.b.server_now(sym) or opened)
            days = int((pd.Timestamp(now) - opened) / pd.Timedelta('1D')) + 14      # + warm-up for the Dow points and MA75
            m15 = self.b.bars(sym, days)[['t', 'o', 'h', 'l', 'c']]
            try:
                digits = int(self.b.mt5.symbol_info(self.b.name(sym)).digits)
            except Exception:
                digits = 5
            ea = str(info.get('key', ''))
            title = f"{ea} · {'エントリー' if kind == 'entry' else '決済'} {opened:%Y-%m-%d %H:%M}（H1）"
            png = tradechart.draw(m15, int(info.get('side', 1)), opened, float(info.get('entry')), float(info.get('sl0')), float(info.get('tp') or 0) or None,
                                  title=title, exit_t=exit_time if kind == 'exit' else None, exit_px=exit_px, R=R, digits=digits)
            if png:
                gas.enqueue('eaTradeImage', dict(account=self.kind, ticket=str(ticket), kind=kind, png=base64.b64encode(png).decode()))
        except Exception as ex:
            logging.warning('trade chart %s %s: %s', ticket, kind, ex)

    # ------------------------------------------------------------------ closed trades -> records
    def sweep_closed(self, deal_reader=None):
        """Tickets we opened that are no longer open: send the result once.
        2026-12-19: only when MT5 really answered with its position list (strict) and, with a deal reader, only once the closing
        deal is found; until then the ticket stays (still managed) and is looked at again every bar, for up to CLOSE_WAIT_SEC."""
        try:
            open_t = {str(p.ticket) for p in self.b.positions(set(MAGIC.values()) | {RV.RES_MAGIC}, strict=True)}
        except Exception as ex:
            logging.warning('closed-trade check skipped (no position list from MT5): %s', ex); return
        wait = self.state.setdefault('close_wait', {})
        for t, info in list(self.state['tickets'].items()):
            if t in open_t:
                wait.pop(t, None)
                continue
            exit_px = profit = None; exit_time = None
            if deal_reader:
                try:
                    exit_px, profit, exit_time = deal_reader(int(t))
                except Exception as ex:
                    logging.warning('deal read %s failed: %s', t, ex); continue
                if exit_px is None and time.time() - wait.setdefault(t, time.time()) < CLOSE_WAIT_SEC:
                    continue                                 # no closing deal yet: not closed as far as we know
            wait.pop(t, None)
            risk = float(info.get('risk_jpy') or 0)
            gas.enqueue('eaTradeClose', dict(account=self.kind, ticket=t, ea=info['key'], exit=exit_px, profit=profit,
                                             exit_time=to_jst(exit_time) if exit_time is not None else '', R=(profit / risk) if (profit is not None and risk) else ''))
            self.notify('exit', f'EA 決済 {info["key"]} #{t} 損益 {profit if profit is not None else "?"}円')
            self._chart(t, 'exit', exit_px=exit_px, exit_time=exit_time, R=(profit / risk) if (profit is not None and risk) else None)
            del self.state['tickets'][t]
        self.save()

    def _clock_holidays(self):
        """What the clock EA found when it compared its Japanese holidays with the Cabinet Office list (its file beside our state file), for the app."""
        x = load_json(Path(self.state_file).with_name(f'clock_holidays_{self.kind}.json'), None)
        try: return ',jphol:' + ':'.join([str(x['at'])] + ['+' + d for d in x['add']] + ['-' + d for d in x['remove']]) if x else ''
        except Exception: return ''

    def heartbeat(self):
        a = self.b.account()
        x = dict(account=self.kind, login=a.get('login'), balance=a['balance'], equity=a['equity'], peak=self.state.get('peak'),
                 dd=(1 - a['equity'] / self.state['peak']) if self.state.get('peak') else 0, positions=len(self.b.positions(set(MAGIC.values()) | {RV.RES_MAGIC})),
                 outbox=gas.pending_count(), time=to_jst(self.b.server_now() or pd.Timestamp.now()), res_kinds=1,
                 caps='min_lot,res_kind' + self._clock_holidays())       # the app enables 最小ロット / シグナルのみ予約 only for a PC that supports them
        if self.state.get('tg_stop'):
            self._push_stop()
        try:
            r = gas.call('eaHeartbeat', x)
            if isinstance(r, dict) and r.get('config'):
                self.set_config(r['config'])
            if isinstance(r, dict):
                self.state['img_ok'] = bool((r.get('features') or {}).get('tradeImage'))   # GAS stores trade images
            if isinstance(r, dict) and isinstance(r.get('reservations'), list):
                self.state['reservations'] = r['reservations']
        except Exception as ex:
            logging.warning('heartbeat failed: %s', ex)
        return x
