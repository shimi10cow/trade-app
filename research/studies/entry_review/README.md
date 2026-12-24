# Entry-area review (2026-12-19/20)

The artifact page 「エントリーエリアの振り返り」: XM bars (D1/H4/H1/M15, review from 2021-12-01 with earlier history per timeframe),
buy / sell areas (boxes), exit / stop lines, the user's trendlines and boxes. Saved in the page's database and mirrored to the
sheet tab EA_EntryAreas (rewritten automatically). EURUSD also shows the EA backtest trades and an automatic area type.

- `page/`: the page = head.html + `<script>` chart_core_rv.js `</script>` + app.html (chart_core_rv.js = chart_core.js with: year on the
  cursor, a small delete button next to the selected object, short exit / stop lines, areas drawn as boxes). The app's chart_core.js is unchanged.
- `mkreview.py SYM...`: the page's data files (data/SYM.json).
- `autotag.py SYM`: area type from the user's own lines (trend-side TL touch, counter TL break, box hold / break) + H4 swings; env recorded only.
- `bt22.py DIR DAYS`, `ext5.py`, `feat22.py`, `match22.py`: EURUSD EA backtest vs areas / extension; `poc_test.py`: daily POC test.
Scripts read the data folders under REVIEW_SP (xmbars/, bb/, dbdump/). Bars and the db dump are not in git.

## Refresh after the user draws (2026-12-20)
1. dump the areas: ArtifactData query `areas` where sym == SYM, out_dir = <scratchpad>/dbdump
2. `python3 autotag.py SYM` (area types -> review/data/auto_SYM.json)
3. `python3 compare.py SYM` (EA trades by position: in / just before / after 1d / 1-3d / 3-14d / opposite / unrelated, and per area the first EA)
4. `python3 late_feat.py SYM` (what the EA sees at a too-late entry vs an in-area one)
Backtests: `btsym.py DIR DAYS SYM` (the symbol's own EAs), `btx.py DIR DAYS TO FROM` (another symbol's rules, research only); `ea_export.py SYM` -> the page's EA trades.

## Rebuilding the scratch data after a new container (2026-12-24)
Scripts read `SP=/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad`; point it at the new scratchpad with a symlink.
- `EURUSD_long_server.pkl` = `/home/user/trade-app/EURUSD_m1_M5.csv.gz` (M5, 2003-05 on) with columns o,h,l,c. **The CSV is in UTC: add 2 hours, 3 hours while New York is on daylight time, to get server time** (checked: the page's M15 Dow pivots then match the bars 225/227; without it every time is 2-3 hours off).
- `review/` = the artifact's files (read_file with paths): index.html, data/check_EURUSD.json, data/dow_EURUSD_*.json, data/ptl_EURUSD.json.
- `long20/ptl_H4_1.0_0.json` = the H4 rows of data/ptl_EURUSD.json; `db10/all.json` = the EURUSD docs of the `areas` collection (objs).
- `page/index.html` = the live page as served (2026-12-24); the older split files (head.html, app.html, chart_core_rv.js) are out of date.
