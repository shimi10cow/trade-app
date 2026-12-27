"""python -m mt5_ea.live.tests.test_offline : with the PC's real-looking settings in the environment, a test reaches nothing; the bot token never gets into a log"""
import logging
import os
import subprocess
import sys

CHILD = '''
import mt5_ea.live.tests, os, tempfile, requests, logging
from mt5_ea.live import gas, runner, tg_stop
from mt5_ea.live.broker import PaperBroker
from mt5_ea import telegram_notify as tg
sent = []; real = requests.Session.send
def send(self, r, **k): sent.append(r.url); return real(self, r, **k)
requests.Session.send = send
R = runner.Runner(PaperBroker(), account_kind='live'); R.emergency_stop()
assert not sent and not gas.URL and not gas.KEY and not tg.configured() and R.state['tg_stop']
for u in ('https://script.google.com/x', 'https://api.telegram.org/x'):
    try: requests.get(u, timeout=3, proxies=dict(http='', https='')); raise SystemExit('reached ' + u)
    except requests.exceptions.ConnectionError: pass
try: import MetaTrader5; raise SystemExit('MT5 is reachable')
except ImportError: pass
print('CHILD OK')
'''


def main():
    env = dict(os.environ, EA_GAS_URL='https://script.google.com/macros/s/none/exec', EA_GAS_KEY='k', EA_TELEGRAM_BOT_TOKEN='1:x', EA_TELEGRAM_CHAT_ID='1')
    r = subprocess.run([sys.executable, '-c', CHILD], env=env, capture_output=True, text=True, encoding='utf-8'); assert 'CHILD OK' in r.stdout, r.stdout + r.stderr
    from mt5_ea import telegram_notify as tg
    tok = '1234567890:AAfake_token-for_the_test_0123456789'; s = f"HTTPSConnectionPool(host='api.telegram.org'): url: /bot{tok}/sendMessage (timed out)"
    os.environ['EA_TELEGRAM_BOT_TOKEN'] = tok; assert tok not in tg.redact(s) and 'timed out' in tg.redact(s)
    os.environ['EA_TELEGRAM_BOT_TOKEN'] = ''; assert tok not in tg.redact(s)                                  # also without knowing the token
    out = []; h = logging.Handler(); h.emit = lambda x: out.append(x.getMessage()); logging.getLogger().addHandler(h)
    os.environ.update(EA_TELEGRAM_BOT_TOKEN=tok, EA_TELEGRAM_CHAT_ID='1'); tg.time.sleep = lambda x: None
    tg.send('error', 'x', dict(notifyError=True)); tg._q.join(); ok, why = tg.connectivity_check(2)
    assert not ok and any('failed after retries' in x for x in out) and not any(tok in x for x in out + [why]), out
    print('offline ok')


if __name__ == '__main__':
    main()
