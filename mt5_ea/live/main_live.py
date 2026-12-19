"""Start the live EA on the MT5 terminal this Python talks to (2026-10-24).

  py -m mt5_ea.live.main_live            (from the repository folder, MT5 terminal logged in to the EA account)

Env:
  EA_ACCOUNT_KIND = demo | live         which EA account this terminal is (settings in the app are per account)
  EA_LIVE_LOGIN   = the account number this process may trade (refuses to start on any other account)
  EA_GAS_URL / EA_GAS_KEY               app backend + key
  EA_TELEGRAM_BOT_TOKEN / EA_TELEGRAM_CHAT_ID
New orders need the app setting 'running' = on AND the EA in mode 'auto'. Until the app sends settings, nothing is traded.
"""
import logging
import os
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from mt5_ea import telegram_notify as telegram  # noqa: E402
from mt5_ea.live import gas, tg_stop  # noqa: E402
from mt5_ea.live.broker import MT5Broker  # noqa: E402
from mt5_ea.live.calendar import CalendarReminders  # noqa: E402
from mt5_ea.live.runner import MAGIC, Runner  # noqa: E402

LOG = Path(os.getenv('EA_LOG_FILE') or Path(__file__).with_name('live.log'))
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s',
                    handlers=[logging.FileHandler(LOG, encoding='utf-8'), logging.StreamHandler()])
HEARTBEAT_SEC = 300
BAR_DELAY_SEC = 5          # wait a few seconds after the M15 close so the bar is final


def clock(b):
    """Broker time for the bar loop: the newer of the EURUSD and the BTCUSD tick (2026-12-19, user).
    EURUSD alone stops at the Friday close, so on weekends no step ran and the BTC EAs (a third of their backtest trades,
    half their profit, are on Saturday / Sunday) never saw a bar. Other symbols get no new bar then, so nothing else runs."""
    ts = []
    for s in ('EURUSD', 'BTCUSD'):
        try:
            t = b.server_now(s)
        except Exception:
            t = None
        if t is not None:
            ts.append(t)
    return max(ts) if ts else None


def deal_reader(b):
    def read(ticket):
        ds = [d for d in b.deals_for(ticket) if int(d.entry) in (1, 3)]      # DEAL_ENTRY_OUT / OUT_BY
        if not ds:
            return None, None, None
        d = ds[-1]
        profit = sum(x.profit + x.swap + x.commission for x in b.deals_for(ticket))
        return d.price, profit, pd.to_datetime(d.time, unit='s')
    return read


def main():
    b = MT5Broker()
    a = b.account()
    lock = os.getenv('EA_LIVE_LOGIN', '').strip()
    if lock and str(a['login']) != lock:
        raise SystemExit(f'account {a["login"]} is not EA_LIVE_LOGIN {lock}: refusing to run')
    kind = os.getenv('EA_ACCOUNT_KIND', 'demo')
    if kind == 'live' and a.get('trade_mode') == 0:
        raise SystemExit('EA_ACCOUNT_KIND=live but this is a demo account')
    R = None

    def note(k, t):
        # quiet policy: entry / exit / signal per the app's switches; errors at most once per 15 min per message
        logging.info('[%s] %s', k, t)
        cfg = {**dict(notifySignal=True, notifyEntry=True, notifyExit=True, notifyError=True), **((R.config.get('notify') or {}) if R else {})}
        if k == 'error':
            telegram.error(t, cfg)
        elif k in ('signal', 'entry', 'exit'):
            telegram.send(k, t, cfg)
        elif k == 'res_signal':                     # a signal-only reservation: always sent (that is its only purpose)
            telegram.send('signal', t, dict(cfg, notifySignal=True))
        else:
            telegram.send('error', t, dict(cfg, notifyError=True)) if k == 'info' and telegram.configured() else None
    R = Runner(b, notify=note, account_kind=kind)
    from mt5_ea.live.registry import SYMBOLS
    for s_ in SYMBOLS:                       # show the symbol mapping once; a missing symbol only skips that instrument
        try:
            logging.info('symbol %s -> %s', s_, b.name(s_))
        except Exception as ex:
            logging.warning('symbol %s not available: %s', s_, ex)
    logging.info('live EA started: account %s (%s) kind=%s, %d EAs, magic %s-%s', a['login'], a['server'], kind, len(MAGIC), min(MAGIC.values()), max(MAGIC.values()))
    note('info', f'EA 起動 {kind} 口座 {a["login"]}')
    last_hb = 0.0; last_slot = None
    down_since = None; last_try = 0.0; last_remind = 0.0; told = False      # MT5 connection lost (e.g. the terminal restarted for an update)
    relay = tg_stop.Relay(kind).start()           # one EA process reads Telegram (long polling), all read its local file
    cal = CalendarReminders(relay.dir)            # economic event reminders (both processes run it; each event is sent once)
    while True:
        if not b.connected():                       # 2026-12-15: reconnect instead of repeating the same error
            t = time.time()
            if down_since is None:                  # quiet: short drops (an update restart) send nothing
                down_since = last_remind = t; told = False
                logging.warning('MT5 connection lost')
            if t - last_try >= 60:
                last_try = t
                try:
                    if b.reconnect(a['login']):
                        mins = (t - down_since) / 60
                        logging.info('MT5 reconnected after %.0f min', mins)
                        if told:                    # a recovery message only when the user was told it was down
                            note('info', f'EA（{kind}）MT5 につなぎ直しました（{mins:.0f}分停止）')
                        down_since = None
                except SystemExit:
                    raise
                except Exception as ex:
                    logging.warning('reconnect failed: %s', ex)
            if down_since is not None:
                if t - last_remind >= 4 * 3600:     # user 2026-12-15: every 4 hours while it stays down
                    last_remind = t; told = True
                    telegram.send('error', f'EA（{kind}）MT5 につながっていません（{(t - down_since) / 3600:.0f}時間）。新規注文なし・保有中の損切りはそのまま。MT5 が開いてログインできているか確認してください', dict(notifyError=True))
                time.sleep(3)
                continue
        try:
            now = clock(b) or pd.Timestamp.utcnow().tz_localize(None)
            slot = now.floor('15min')
            daily_slot = now.hour == 23 and 45 <= now.minute <= 55
            if (slot != last_slot and (now - slot).total_seconds() >= BAR_DELAY_SEC) or daily_slot:
                R.refresh_reservations()             # reservations made in the app just before this bar closed
                for line in R.step():
                    logging.info(line)
                R.sweep_closed(deal_reader(b))
                last_slot = slot
            if time.time() - last_hb >= HEARTBEAT_SEC:
                R.heartbeat(); last_hb = time.time()
            try:
                cal.step(lambda t: telegram.send('calendar', t, dict(notifyCalendar=True)))
            except Exception as ex:
                logging.warning('calendar reminders failed: %s', ex)
            gas.flush()
            cmds = relay.pending(R.state)                    # Telegram emergency stop: commands arrive through the local file (tg_stop.Relay)
            if cmds:
                for cmd in cmds:
                    if cmd == 'stop':
                        R.emergency_stop()
                        telegram.send('error', f'EA（{kind}）を停止しました。新しい注文は出しません（保有中の損切りはそのまま）。再開はアプリで「稼働」', dict(notifyError=True))
                    elif cmd == 'status':
                        telegram.send('error', f'EA（{kind}）{"稼働中" if R.config.get("running") else "停止中"} 口座 {a["login"]}', dict(notifyError=True))
                R.save()
        except Exception as ex:
            logging.exception('loop error')
            note('error', f'EA エラー: {ex}')
        time.sleep(3)


if __name__ == '__main__':
    main()
