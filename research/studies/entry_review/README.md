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
