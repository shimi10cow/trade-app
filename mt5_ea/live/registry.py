"""The adopted EAs (research/INSTRUMENT_PROFILES.md, RESEARCH_LOG §106) as one table the live runner walks through (2026-10-24).
2026-11-02 (docs/EA_PLAN_20261102.md): H4 opening gate on C@USDJPY, T@US30, Q@XAGUSD, Q@US30, DS@JP225; H4 MA75 slope gate on
R@EURUSD; new trend EA P@ on XAUUSD / EURUSD / USDJPY.
2026-11 (RESEARCH_LOG §158): P's 'not after a long H1 run' gate on C@EURUSD and A@EURUSD, 'no level bounce' gate on T@US30.
2026-11-04 (RESEARCH_LOG §176 / §174): P@US500 / P@US100; J2@USDJPY weekly trend instead of the hour window.
2026-11-03 (RESEARCH_LOG §164-§166): new return move RM@ on EURUSD / XAUUSD (A@EURUSD stays off in the app).
2026-11-07 (docs/OPEN_ITEMS.md): DL@EURUSD / DL@USDJPY (daily-line zone), HL@EURUSD (H4 trendline), Q@BTCUSD; Q one setting + run filter
(Q@XAGUSD without the H4 gate, Q@US30 off in the app); lower-high exit on J2@USDJPY / P@USDJPY for new entries.
2026-11-07 later (docs/OPEN_ITEMS.md): IX@US30 / US500 / US100 / JP225 (index H4 turn after a down trend, one rule for the four);
gold S stop +0.5 ATR / trail from +2R / skip after a 1 ATR run, silver Q far-stop skip (both for entries from 2026-11-09).
2026-11-08 (docs/OPEN_ITEMS.md): CA@AUDJPY (AUDJPY-only C with the H4 Dow trend, eas/ca.py); C@USDJPY H4 triangle skip on.
2026-11-08 later: Q@AUDJPY (FX Q, eas/q.py run_fx).
2026-11-15 (docs/OPEN_ITEMS.md D19): DB@ / DC@ / DW@ on the 7 FX pairs (eas/dsc.py: H4 level + M15 Dow turn scored by the user's lines;
B = 1st level after an H4 major reversal, H4 swing trail; C = shallow pullback level, M15 swing trail; W = double top / bottom neck,
H4 then H1 trail from +3R). USDJPY kept but can be switched off in the app (the user doubts it).
2026-11-16: DY@ (D1 swing bands, scene 'Y') added, off by default.
2026-11-18: DR@ (eas/dsc.py scene 'R', H4 押し安値 / 戻り高値 rebound, DISCRETIONARY_RULES §14-17) on 17 symbols, off until the app turns it on.
2026-11-18: DX@ (eas/dsc.py scene 'X', H4 gateway return move, DISCRETIONARY_RULES §18) on 13 symbols (indices buy only), off until the app turns it on;
D@ on USDJPY: W only (DB@USDJPY / DC@USDJPY switched off in the app). DA@ / DY@ are not used (hidden and always off in the app;
kept here only so the magic numbers stay the same).
2026-11-16: D@ rules updated (band >= 2 H4 swings, C exits on H4, W on H1 then M15 from +5R) and scene A added as DA@ (optional).

Each entry: key (EA@SYMBOL), symbol, the function that runs it on Frames, lot weight (full by default; half selectable in the app), filters applied to
NEW entries only (BTC: no Saturday / Sunday entries), and how much M15 history the EA needs.
All functions return dict(trades, open, pending) from the research-identical logic (mt5_ea/live/eas/*).
"""
from dataclasses import dataclass, field
from typing import Callable

import pandas as pd

from .eas import a as A_, c as C_, ca as CA, ds as DS, dsc as DSC, h4lines as H4L, ix as IX, j2 as J2, l as L_, nt as NT, q as Q, rm as RM, rsi2 as M, rt as RT, s as S_, tl as TL
from .eas.h4gate import gate
from .eas.pgate import gate as pgate
from .eas.wave import axis_filter


@dataclass
class EA:
    key: str
    symbol: str
    run: Callable                      # run(F, env) -> dict(trades, open, pending)
    weight: float = 1.0                # default lot weight (half lot for gold S / Q)
    weight_choices: tuple = (1.0,)     # weights the app may switch to (gold S / Q: half or full)
    window_days: int = 600             # M15 history the live run needs
    warm_days: int = 250               # part of the window only used to build the state
    entry_ok: Callable = field(default=lambda t: True)   # extra check on a new entry's signal time
    weekly: bool = False               # needs the broker's W1 bars (F.W1)


weekdays = lambda t: pd.Timestamp(t).dayofweek < 5

ADOPTED = [
    EA('R@EURUSD', 'EURUSD', gate(lambda F, env: RT.run(F, 'R2c', env=env), 'slope'), window_days=1100, warm_days=750),   # range score: 3000 H4 bars
    EA('T2@EURUSD', 'EURUSD', lambda F, env: axis_filter(F, RT.run_switch(F, 'T1t', env=env, sl_fn=H4L.near_skip(F)))),   # H4 line within 1R ahead: skip (2026-11-15~); trail from +1.5R for entries from 2026-12-18 (rt.run_switch)
    EA('T@US30', 'US30', pgate(gate(lambda F, env: RT.run(F, 'T1t', env=env), 'open'), 'band')),
    EA('L@EURUSD', 'EURUSD', lambda F, env: L_.run(F, env=env)),
    EA('L2@XAUUSD', 'XAUUSD', lambda F, env: L_.run(F, room=1.0, env=env)),
    EA('A@EURUSD', 'EURUSD', pgate(lambda F, env: A_.run(F, env=env), 'ext')),
    EA('C@EURUSD', 'EURUSD', pgate(lambda F, env: C_.run(F, env=env), 'ext')),
    EA('C@USDJPY', 'USDJPY', gate(lambda F, env: C_.run(F, strength=True, notri=True, env=env), 'open')),   # 2026-11-08: H4 triangle skip on (as EURUSD)
    EA('J2@USDJPY', 'USDJPY', lambda F, env: J2.run(F, **J2.ADOPTED['USDJPY']), weekly=True),   # 2026-11-04: weekly trend, no hour window
    EA('S@XAUUSD', 'XAUUSD', lambda F, env: S_.run_adopted(F, 'XAUUSD'), weight_choices=(0.5, 1.0)),   # 2026-11-07: stop +0.5, trail from +2R, run skip (new entries)
    EA('S@BTCUSD', 'BTCUSD', lambda F, env: S_.run(F, *S_.ADOPTED['BTCUSD']), entry_ok=weekdays),
    EA('Q@XAUUSD', 'XAUUSD', lambda F, env: Q.run(F, *Q.ADOPTED['XAUUSD'], run_max=Q.RUN_MAX['XAUUSD']), weight_choices=(0.5, 1.0)),
    EA('Q@XAGUSD', 'XAGUSD', lambda F, env: Q.run(F, *Q.ADOPTED['XAGUSD'], run_max=Q.RUN_MAX['XAGUSD'], far_max=Q.FAR_MAX['XAGUSD'],
                                                  far_from=Q.FAR_FROM['XAGUSD'])),   # 2026-11-07: common Q setting, no H4 gate; far-stop skip
    EA('Q@US30', 'US30', gate(lambda F, env: Q.run(F, *Q.ADOPTED['US30']), 'open')),   # off in the app from 2026-11-07 (kept for the magic numbers)
    EA('M@US30', 'US30', lambda F, env: M.run(F, **M.ADOPTED['US30'])),
    EA('M@US500', 'US500', lambda F, env: M.run(F, **M.ADOPTED['US500'])),
    EA('DS@JP225', 'JP225', gate(lambda F, env: DS.run_adopted(F, 'JP225'), 'open')),
    EA('DS@US500', 'US500', lambda F, env: DS.run_adopted(F, 'US500')),
    EA('DS@XAUUSD', 'XAUUSD', lambda F, env: DS.run_adopted(F, 'XAUUSD')),
    # P: new trend EA (2026-11-02): appended at the end so the existing magic numbers stay the same
    EA('P@XAUUSD', 'XAUUSD', lambda F, env: NT.run(F, 'XAUUSD'), window_days=800, warm_days=400),
    EA('P@EURUSD', 'EURUSD', lambda F, env: NT.run(F, 'EURUSD'), window_days=800, warm_days=400),
    EA('P@USDJPY', 'USDJPY', lambda F, env: NT.run(F, 'USDJPY'), weight_choices=(0.5, 1.0), window_days=800, warm_days=400),   # half lot selectable in the app
    # RM: return move after a long H4 trend (2026-11-03), appended at the end so the magic numbers stay the same
    EA('RM@EURUSD', 'EURUSD', lambda F, env: RM.run(F), window_days=800, warm_days=400),
    EA('RM@XAUUSD', 'XAUUSD', lambda F, env: RM.run(F), window_days=800, warm_days=400),
    # P on US indices (2026-11-04, RESEARCH_LOG §176): same rules as P@XAUUSD etc. (half lot selectable in the app; the user decides)
    EA('P@US500', 'US500', lambda F, env: NT.run(F, 'US500'), weight_choices=(0.5, 1.0), window_days=800, warm_days=400),
    EA('P@US100', 'US100', lambda F, env: NT.run(F, 'US100'), weight_choices=(0.5, 1.0), window_days=800, warm_days=400),
    # 2026-11-07 (docs/OPEN_ITEMS.md, the user's chart checks): trendline EAs and Q on BTC, appended so the magic numbers stay the same
    EA('DL@EURUSD', 'EURUSD', lambda F, env: TL.run_daily(F), window_days=1100, warm_days=750),     # daily-line zone
    EA('DL@USDJPY', 'USDJPY', lambda F, env: TL.run_daily(F), window_days=1100, warm_days=750),
    EA('HL@EURUSD', 'EURUSD', lambda F, env: TL.run_h4(F), window_days=800, warm_days=400),        # H4 trendline (L / L2 rebuilt)
    EA('Q@BTCUSD', 'BTCUSD', lambda F, env: Q.run(F, *Q.ADOPTED['BTCUSD'], run_max=Q.RUN_MAX['BTCUSD'])),
    # 2026-11-07: index H4 turn after a down trend (buy only, the four indices as one instrument), appended so the magic numbers stay
    EA('IX@US30', 'US30', lambda F, env: IX.run(F), weight_choices=(0.5, 1.0), window_days=800, warm_days=400),
    EA('IX@US500', 'US500', lambda F, env: IX.run(F), weight_choices=(0.5, 1.0), window_days=800, warm_days=400),
    EA('IX@US100', 'US100', lambda F, env: IX.run(F), weight_choices=(0.5, 1.0), window_days=800, warm_days=400),
    EA('IX@JP225', 'JP225', lambda F, env: IX.run(F), weight_choices=(0.5, 1.0), window_days=800, warm_days=400),
    # 2026-11-08: AUDJPY-only C with the H4 Dow trend (eas/ca.py), appended so the magic numbers stay the same
    EA('CA@AUDJPY', 'AUDJPY', lambda F, env: CA.run(F, env=env), window_days=800, warm_days=400),
    EA('Q@AUDJPY', 'AUDJPY', lambda F, env: Q.run_fx(F, env=env), window_days=800, warm_days=400),   # 2026-11-08: FX Q (H4 Dow way, daily side)
    # 2026-11-15: D@ (eas/dsc.py), B / C / W on the 7 FX pairs, appended so the magic numbers stay the same
    EA('DB@EURUSD', 'EURUSD', lambda F, env, _s='B': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DC@EURUSD', 'EURUSD', lambda F, env, _s='C': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DW@EURUSD', 'EURUSD', lambda F, env, _s='W': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DB@USDJPY', 'USDJPY', lambda F, env, _s='B': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DC@USDJPY', 'USDJPY', lambda F, env, _s='C': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DW@USDJPY', 'USDJPY', lambda F, env, _s='W': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DB@AUDJPY', 'AUDJPY', lambda F, env, _s='B': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DC@AUDJPY', 'AUDJPY', lambda F, env, _s='C': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DW@AUDJPY', 'AUDJPY', lambda F, env, _s='W': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DB@EURJPY', 'EURJPY', lambda F, env, _s='B': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DC@EURJPY', 'EURJPY', lambda F, env, _s='C': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DW@EURJPY', 'EURJPY', lambda F, env, _s='W': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DB@GBPJPY', 'GBPJPY', lambda F, env, _s='B': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DC@GBPJPY', 'GBPJPY', lambda F, env, _s='C': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DW@GBPJPY', 'GBPJPY', lambda F, env, _s='W': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DB@GBPUSD', 'GBPUSD', lambda F, env, _s='B': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DC@GBPUSD', 'GBPUSD', lambda F, env, _s='C': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DW@GBPUSD', 'GBPUSD', lambda F, env, _s='W': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DB@AUDUSD', 'AUDUSD', lambda F, env, _s='B': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DC@AUDUSD', 'AUDUSD', lambda F, env, _s='C': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DW@AUDUSD', 'AUDUSD', lambda F, env, _s='W': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    # 2026-11-16: D@ scene A (an older level with a band touched >= 2 times), optional, appended so the magic numbers stay the same
    EA('DA@EURUSD', 'EURUSD', lambda F, env, _s='A': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DA@USDJPY', 'USDJPY', lambda F, env, _s='A': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DA@AUDJPY', 'AUDJPY', lambda F, env, _s='A': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DA@EURJPY', 'EURJPY', lambda F, env, _s='A': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DA@GBPJPY', 'GBPJPY', lambda F, env, _s='A': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DA@GBPUSD', 'GBPUSD', lambda F, env, _s='A': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DA@AUDUSD', 'AUDUSD', lambda F, env, _s='A': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    # 2026-11-16: DY@ = D1 swing bands with >= 4 H4 swings, M15 Dow turn (eas/dsc.py scene 'Y'), appended so the magic numbers stay the same
    EA('DY@EURUSD', 'EURUSD', lambda F, env, _s='Y': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DY@USDJPY', 'USDJPY', lambda F, env, _s='Y': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DY@AUDJPY', 'AUDJPY', lambda F, env, _s='Y': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DY@EURJPY', 'EURJPY', lambda F, env, _s='Y': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DY@GBPJPY', 'GBPJPY', lambda F, env, _s='Y': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DY@GBPUSD', 'GBPUSD', lambda F, env, _s='Y': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DY@AUDUSD', 'AUDUSD', lambda F, env, _s='Y': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    # 2026-11-18: DR@ = H4 major protected swing rebound (eas/dsc.py scene 'R'), 17 symbols (not USDJPY), appended so the magic numbers stay the same
    EA('DR@EURUSD', 'EURUSD', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@GBPUSD', 'GBPUSD', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@USDCHF', 'USDCHF', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@USDCAD', 'USDCAD', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@AUDUSD', 'AUDUSD', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@EURJPY', 'EURJPY', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@GBPJPY', 'GBPJPY', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@CADJPY', 'CADJPY', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@CHFJPY', 'CHFJPY', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@AUDJPY', 'AUDJPY', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@US30', 'US30', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@US500', 'US500', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@US100', 'US100', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@JP225', 'JP225', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@XAUUSD', 'XAUUSD', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@XAGUSD', 'XAGUSD', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DR@BTCUSD', 'BTCUSD', lambda F, env, _s='R': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    # 2026-11-18: DX@ = H4 gateway return move (eas/dsc.py scene 'X'); indices buy only; appended so the magic numbers stay the same
    EA('DX@EURUSD', 'EURUSD', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@GBPUSD', 'GBPUSD', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@AUDUSD', 'AUDUSD', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@EURJPY', 'EURJPY', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@GBPJPY', 'GBPJPY', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@AUDJPY', 'AUDJPY', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@XAUUSD', 'XAUUSD', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@XAGUSD', 'XAGUSD', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@BTCUSD', 'BTCUSD', lambda F, env, _s='X': DSC.run(F, _s, env=env), window_days=900, warm_days=500),
    EA('DX@US30', 'US30', lambda F, env, _s='X': DSC.run(F, _s, env=env, sides=(1,)), window_days=900, warm_days=500),
    EA('DX@US500', 'US500', lambda F, env, _s='X': DSC.run(F, _s, env=env, sides=(1,)), window_days=900, warm_days=500),
    EA('DX@US100', 'US100', lambda F, env, _s='X': DSC.run(F, _s, env=env, sides=(1,)), window_days=900, warm_days=500),
    EA('DX@JP225', 'JP225', lambda F, env, _s='X': DSC.run(F, _s, env=env, sides=(1,)), window_days=900, warm_days=500),
]
BY_KEY = {e.key: e for e in ADOPTED}
SYMBOLS = sorted({e.symbol for e in ADOPTED})
assert len(ADOPTED) == 101
