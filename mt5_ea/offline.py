"""Tests never reach the real app, Telegram or MT5 (2026-12-27: test_together on the EA PC posted eaStop to the real GAS and stopped the live EA,
because the PC keeps EA_GAS_URL / EA_GAS_KEY in the user's environment). Called by mt5_ea/*/tests/__init__.py, before any test is loaded."""
import os
import socket
import sys
import tempfile

LOCAL = ('127.0.0.1', '::1', 'localhost')


def enforce():
    for k in list(os.environ):
        if k.startswith(('EA_', 'CLOCK_')) and k != 'CLOCK_BARS' or k.lower() in ('http_proxy', 'https_proxy', 'all_proxy'): del os.environ[k]                 # addresses, keys, logins, terminals, files; a proxy on this machine would be a way out
    d = tempfile.mkdtemp(prefix='ea_test_')                                                          # the defaults would be files in the program folder
    os.environ.update(EA_ACCOUNT_KIND='test', EA_STATE_FILE=f'{d}/state.json', EA_CONFIG_FILE=f'{d}/config.json', EA_OUTBOX_DB=f'{d}/outbox.sqlite3')
    g = sys.modules.get('mt5_ea.live.gas')
    if g is not None: g.URL = g.KEY = ''
    sys.modules['MetaTrader5'] = None                                                                # import MetaTrader5 -> ImportError
    if getattr(socket.socket, '_ea_offline', False): return
    real = socket.socket.connect

    def connect(self, address):
        if isinstance(address, tuple) and str(address[0]) not in LOCAL: raise ConnectionRefusedError('test: no connection to the internet')
        return real(self, address)
    socket.socket.connect = connect; socket.socket.connect_ex = lambda self, a: connect(self, a) or 0; socket.socket._ea_offline = True
