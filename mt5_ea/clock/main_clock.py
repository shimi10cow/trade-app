"""Start クロック on the MT5 terminal of one account:  py -m mt5_ea.clock.main_clock   (env as mt5_ea/live/main_live.py; demo and real account: one process each)

Reads the settings the live EA keeps on disk (EA_CONFIG_FILE, refreshed from the app every 5 minutes; Telegram /stop writes there too).
Own files: CLOCK_STATE_FILE, CLOCK_LOG_FILE and an outbox of its own (set EA_OUTBOX_DB to a file of its own).
"""
import logging
import os
import sys
import threading
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from mt5_ea import telegram_notify as telegram  # noqa: E402

HERE = Path(__file__).resolve().parent


def deal_reader(b):
    """(exit price, result, time) of a closed position, (None, None, None) while MT5 has no closing deal. As in live/main_live.py."""
    def read(ticket):
        al = b.deals_for(ticket); ds = [d for d in al if int(d.entry) in (1, 3)]
        if not ds: return None, None, None
        return ds[-1].price, sum(x.profit + x.swap + x.commission for x in al), pd.to_datetime(ds[-1].time, unit='s')
    return read


def background(h, gas):
    """Everything that talks to the internet: never in the loop that sends the orders."""
    while True:
        try: gas.flush()
        except Exception as ex: logging.warning('outbox: %s', ex)
        try: h.check_holidays(pd.Timestamp.now('UTC'))
        except Exception as ex: logging.warning('holidays: %s', ex)
        time.sleep(20)


def main():
    from mt5_ea.clock.clock import Clock, KEYS, Settings, to_utc
    from mt5_ea.live import gas
    from mt5_ea.live.alerts import _single_instance
    from mt5_ea.live.broker import MT5Broker
    kind = os.getenv('EA_ACCOUNT_KIND', 'demo'); cfg_file = os.environ['EA_CONFIG_FILE']
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', force=True,
                        handlers=[logging.FileHandler(os.getenv('CLOCK_LOG_FILE') or HERE / 'clock.log', encoding='utf-8'), logging.StreamHandler()])
    b = MT5Broker(); a = b.account(); lock = os.getenv('EA_LIVE_LOGIN', '').strip()
    if lock and str(a['login']) != lock: raise SystemExit(f'account {a["login"]} is not EA_LIVE_LOGIN {lock}: refusing to run')
    if (kind == 'live') == (a.get('trade_mode') == 0): raise SystemExit(f'EA_ACCOUNT_KIND={kind} does not fit this account: refusing to run')
    if not lock: raise SystemExit('EA_LIVE_LOGIN is not set: refusing to run')
    state = Path(os.getenv('CLOCK_STATE_FILE') or HERE / f'clock_state_{kind}.json'); only = _single_instance(state.with_suffix('.lock'))   # noqa: F841 (held for life)
    if only is None: print('この口座のクロックはもう動いています', flush=True); raise SystemExit(3)
    alive = state.with_suffix('.alive')
    config = Settings(cfg_file)

    def note(k, t):
        logging.info('[%s] %s', k, t); c = {**dict(notifySignal=True, notifyEntry=True, notifyExit=True, notifyError=True), **(config().get('notify') or {})}
        (telegram.error(t, c) if k == 'error' else telegram.send(k, t, c))
    h = Clock(b, config, state, kind, note, gas.enqueue)
    logging.info('clock started: account %s, %d EA-symbol pairs, running=%s', a['login'], len(KEYS), h.running()); last = 0.0
    threading.Thread(target=background, args=(h, gas), daemon=True).start()
    while True:
        try: alive.touch()                                  # the watcher restarts a clock whose loop has hung (file older than 5 minutes)
        except OSError: pass
        try:
            if not b.connected():
                logging.warning('MT5 connection lost'); b.reconnect(a['login']); time.sleep(10); continue
            now = pd.Timestamp.now('UTC'); h.step(now)
            if time.time() - last >= 60:
                last = time.time(); h.sweep(now, deal_reader(b))
                q = b.server_now('USDJPY')
                if q is not None and (to_utc([q])[0] - now).total_seconds() > 10:
                    h.say(now, 'clock', 'error', 'クロック：PC の時計が遅れています。時刻合わせをしてください', 3600)
        except SystemExit: raise
        except Exception as ex:
            logging.exception('loop error'); telegram.error(f'クロック エラー: {ex}', dict(notifyError=True))
        time.sleep(1)


if __name__ == '__main__':
    main()
