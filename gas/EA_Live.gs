/**
 * EA_Live.gs — backend for the new live EAs (2026-10-24, docs/EA_SYSTEM_PLAN.md).
 * Add this file to the Apps Script project next to Code.gs. Code.gs routes every action starting with "ea" here
 * (see the two lines at the top of doGet / doPost).
 *
 * Keys (Script properties): EA_KEY for the EA PC, APP_KEY for the phone app. Run eaSetupKeys() once in the editor:
 * it creates both keys and prints them in the log. Every ea* call must carry the matching key.
 *
 * Sheets (created on first use):
 *   EA_Config  : Account | ConfigJSON | UpdatedAt        one row per account (demo / live)
 *   EA_Status  : Account | ... | UpdatedAt               one row per account, overwritten by each heartbeat
 *   EA_Daily   : Date | Account | Balance | Equity | Peak | DD    one row per account per day
 *   EA_Trades  : one row per EA trade (opened, then updated when closed)
 *   EA_Log     : errors and signals that were not traded (kept 90 days)
 *   Reservations : reservation entries (予約) made in the app; the EA PC reads the waiting ones and enters on the stochastic trigger
 * Times are written in Japan time with the offset, e.g. 2026-10-24 21:15+09:00.
 */
const EAL_ = {
  config: ['Account', 'ConfigJSON', 'UpdatedAt'],
  status: ['Account', 'Login', 'Balance', 'Equity', 'Peak', 'DD', 'Positions', 'Outbox', 'EATime', 'UpdatedAt', 'Caps'],   // Caps: what the PC's EA code supports (min_lot, res_kind)
  daily: ['Date', 'Account', 'Balance', 'Equity', 'Peak', 'DD'],
  trades: ['TradeID', 'Account', 'Source', 'EA', 'Symbol', 'Direction', 'Ticket', 'SignalTime', 'EntryTime', 'EntryPrice', 'SLPrice', 'TPPrice',
           'Lot', 'RiskJPY', 'LotMult', 'Weight', 'Reason', 'Note', 'ExitTime', 'ExitPrice', 'Profit', 'R', 'Status', 'CreatedAt', 'UpdatedAt',
           'TargetPrice', 'Spread', 'Slip', 'Comment', 'CommentAt', 'EntryImage', 'ExitImage', 'Verdict', 'Tags', 'ExitVerdict', 'ExitTags', 'ExitWantImage', 'Excluded', 'Lines', 'ChartData', 'ChartClosed', 'ChartExit'],   // ChartData: Drive id of the live chart data (trade_chart.html, 2026-11-27)
             // Lines: lines / boxes drawn in the report (JSON, 2026-11-21)
             // Excluded: left out of every result by the trader (2026-11-20; text = when + why, empty = counted)
             // Exit*: the trader's view of the exit (2026-11-13)   // Verdict / Tags: the trader's mark from the app (2026-11-12)   // Comment: the trader's own note from the app (2026-10-30)   // order quality: price when the order was sent, spread then, fill - target (+ = worse)
  log: ['Time', 'Account', 'Level', 'EA', 'Message'],
  alerts: ['ID', 'Time', 'Symbol', 'Direction', 'Kind', 'Method', 'Line', 'Price', 'ATR', 'D1', 'H1', 'Touch', 'Born', 'CreatedAt', 'Profile', 'Timing', 'Met', 'N'],   // discretionary alerts from the PC (mt5_ea/live/alerts.py, 2026-11-21)
  repmarks: ['ID', 'Account', 'EA', 'Symbol', 'Direction', 'Time', 'Verdict', 'Tags', 'Comment', 'ExitVerdict', 'ExitTags', 'Lines', 'UpdatedAt'],   // marks on backtest-only trades (missed entries) from the report (2026-11-21)
  health: ['Date', 'Account', 'EA', 'Trades', 'WinPct', 'AvgR', 'PF', 'SumR', 'BtWinPct', 'BtAvgR', 'BtPF', 'Judge', 'AvgSlip', 'AvgSpread'],
  sigmarks: ['SigID', 'Account', 'EA', 'Symbol', 'Direction', 'Price', 'SL', 'Status', 'SignalTime', 'Verdict', 'Tags', 'Comment', 'UpdatedAt'],   // marks on signals that were not traded (2026-11-12)
  res: ['ResID', 'Account', 'Symbol', 'Direction', 'Trigger', 'SLPrice', 'TPPrice', 'LotMode', 'LotValue', 'Status', 'TradeID', 'Note', 'CreatedAt', 'UpdatedAt', 'SLMode', 'Kind']
};
const EAL_SHEETS_ = {config: 'EA_Config', status: 'EA_Status', daily: 'EA_Daily', trades: 'EA_Trades', log: 'EA_Log', res: 'Reservations', health: 'EA_Health', sigmarks: 'EA_SignalMarks', repmarks: 'EA_ReportMarks', alerts: 'EA_Alerts'};

function eaSetupKeys() {
  const p = PropertiesService.getScriptProperties();
  ['EA_KEY', 'APP_KEY'].forEach(k => {
    if (!p.getProperty(k)) p.setProperty(k, Utilities.getUuid().replace(/-/g, ''));
    Logger.log(k + ' = ' + p.getProperty(k));
  });
}

function ealNow_() { return Utilities.formatDate(new Date(), 'Asia/Tokyo', "yyyy-MM-dd HH:mm") + '+09:00'; }

function ealSheet_(kind) {
  const ss = SpreadsheetApp.openById(SPREADSHEET_ID), name = EAL_SHEETS_[kind];
  let sh = ss.getSheetByName(name);
  if (!sh) { sh = ss.insertSheet(name); sh.getRange(1, 1, 1, EAL_[kind].length).setValues([EAL_[kind]]); sh.setFrozenRows(1); }
  else if (sh.getLastColumn() < EAL_[kind].length) sh.getRange(1, 1, 1, EAL_[kind].length).setValues([EAL_[kind]]);   // columns added later
  return sh;
}

function ealRows_(kind) {
  const sh = ealSheet_(kind), n = sh.getLastRow();
  if (n < 2) return [];
  const h = EAL_[kind], v = sh.getRange(2, 1, n - 1, h.length).getValues();
  return v.map((r, i) => { const o = {_row: i + 2}; h.forEach((k, j) => o[k] = r[j] instanceof Date ? Utilities.formatDate(r[j], 'Asia/Tokyo', 'yyyy-MM-dd HH:mm') : r[j]); return o; });
}

function ealWriteRow_(kind, row, obj) {     // row = sheet row number or null to append; one setValues call
  const sh = ealSheet_(kind), h = EAL_[kind], vals = [h.map(k => (obj[k] === undefined || obj[k] === null) ? '' : obj[k])];
  if (row) sh.getRange(row, 1, 1, h.length).setValues(vals); else sh.getRange(sh.getLastRow() + 1, 1, 1, h.length).setValues(vals);
}

function ealAuth_(body, who) {
  const want = PropertiesService.getScriptProperties().getProperty(who === 'ea' ? 'EA_KEY' : 'APP_KEY');
  if (!want) throw new Error('key not set up: run eaSetupKeys() in the editor');
  if (String(body.key || '') !== want) throw new Error('bad key');
}

const EAL_EA_ACTIONS_ = {eaReportUpload: 1, eaNeedImages: 1, eaEntryImages: 1, eaPairEnv: 1, eaAlert: 1, eaReportData: 1, eaTradeImage: 1, eaHeartbeat: 1, eaTradeOpen: 1, eaTradeClose: 1, eaSignal: 1, eaLog: 1, eaResList: 1, eaResFilled: 1, eaImportBatch: 1, eaStop: 1, eaImportSettings: 1, eaTradeChart: 1, eaPairChartUpload: 1, eaChartReqTake: 1};
const EAL_APP_ACTIONS_ = {eaImportTrend: 1, eaImportRepair: 1, eaTradeComment: 1, eaTradeExclude: 1, eaSignalMark: 1, eaGetDashboard: 1, eaSaveConfig: 1, eaGetTrades: 1, eaResSave: 1, eaImportRequest: 1, eaImportStatus: 1, eaImportAdopt: 1, eaImportLink: 1, eaImportSplit: 1, eaImportMerge: 1, eaImportDiscard: 1, eaImportCancel: 1, eaImportSaveSettings: 1, eaImportRestore: 1, eaImportPurge: 1, eaImportUnadopt: 1, eaChartGet: 1, eaChartLines: 1, eaChartLog: 1};

/** Router: called from doGet / doPost for every action starting with "ea". */
function routeEALive_(action, body) {
  try {
    if (action === 'eaReportMark') {                    // the report page (no pass phrase): only this key, only marks and lines (2026-11-21)
      const rk = PropertiesService.getScriptProperties().getProperty('REPORT_KEY');
      if (!rk || String(body.key || '') !== rk) throw new Error('report key does not match: make the report again');
      const lock = LockService.getScriptLock(); lock.waitLock(20000);
      try { return ealReportMark_(body); } finally { lock.releaseLock(); }
    }
    if (action === 'eaLineLog') {                       // the report's 「📅 この日の線で見る」 (2026-11-30)
      const rk = PropertiesService.getScriptProperties().getProperty('REPORT_KEY');
      if (!rk || String(body.key || '') !== rk) throw new Error('report key does not match: make the report again');
      return {success: true, log: ealLineLogRead_(String(body.scope || ''))};
    }
    if (action === 'eaChartRequest') {                  // the report's 「🔄 更新」 buttons (2026-11-30): same key as the marks
      const rk = PropertiesService.getScriptProperties().getProperty('REPORT_KEY');
      if (!rk || String(body.key || '') !== rk) throw new Error('report key does not match: make the report again');
      return ealChartRequest_(body);
    }
    if (EAL_EA_ACTIONS_[action]) ealAuth_(body, 'ea');
    else if (EAL_APP_ACTIONS_[action]) ealAuth_(body, 'app');
    else return null;                                   // not ours: let Code.gs handle it (old EA actions)
    const fn = {eaHeartbeat: ealHeartbeat_, eaTradeOpen: ealTradeOpen_, eaTradeClose: ealTradeClose_, eaSignal: ealSignal_, eaLog: ealLog_,
                eaPairEnv: ealPairEnv_, eaReportUpload: ealReportUpload_, eaNeedImages: b2 => impNeedImages_(b2), eaEntryImages: b2 => impSetImages_(b2), eaAlert: ealAlert_, eaReportData: ealReportData_, eaGetDashboard: ealDashboard_, eaTradeComment: ealTradeComment_, eaTradeExclude: ealTradeExclude_, eaSignalMark: ealSignalMark_, eaTradeImage: ealTradeImage_, eaSaveConfig: ealSaveConfig_, eaGetTrades: ealGetTrades_,
                eaResList: ealResList_, eaResFilled: ealResFilled_, eaResSave: ealResSave_, eaStop: ealStop_,
                eaImportSettings: () => ({success: true, settings: JSON.parse(PropertiesService.getScriptProperties().getProperty('IMPORT_SETTINGS') || '{}')}),
                eaImportBatch: b2 => impBatch_(b2), eaImportRequest: b2 => impRequest_(b2), eaImportStatus: () => impStatus_(),
                eaImportAdopt: b2 => impAdopt_(b2), eaImportTrend: b2 => impTrend_(b2), eaImportRepair: () => impRepair_(), eaImportLink: b2 => impLink_(b2), eaImportSplit: b2 => impSplit_(b2),
                eaImportMerge: b2 => impMerge_(b2), eaImportDiscard: b2 => impDiscard_(b2),
                eaImportSaveSettings: b2 => impSaveSettings_(b2),
                eaImportRestore: b2 => impRestore_(b2), eaImportPurge: b2 => impPurge_(b2), eaImportUnadopt: b2 => impUnadopt_(b2),
                eaTradeChart: b2 => impSetChart_(b2), eaPairChartUpload: ealPairChartUpload_, eaChartReqTake: ealChartReqTake_, eaChartGet: b2 => impGetChart_(b2), eaChartLines: b2 => impSetChartLines_(b2), eaChartLog: b2 => ({success: true, log: ealLineLogRead_(chartScope_(b2.entryId))}),
                eaImportCancel: () => { PropertiesService.getScriptProperties().deleteProperty('IMPORT_REQUEST'); return {success: true}; }}[action];
    if (/^eaImport/.test(action) && typeof impBatch_ !== 'function') throw new Error('add Trades.gs to the Apps Script project');
    const lock = LockService.getScriptLock();
    const write = !(action === 'eaNeedImages' || action === 'eaImportTrend' || action === 'eaReportData' || action === 'eaGetDashboard' || action === 'eaGetTrades' || action === 'eaResList' || action === 'eaImportStatus' || action === 'eaImportSettings' || action === 'eaChartGet' || action === 'eaChartLog');
    if (write) lock.waitLock(20000);
    try { return fn(body); } finally { if (write) lock.releaseLock(); }
  } catch (e) {
    return {success: false, error: String(e && e.message || e)};
  }
}

function ealConfigFor_(account) {
  const r = ealRows_('config').find(x => String(x.Account) === String(account));
  if (!r) return null;
  try { return JSON.parse(r.ConfigJSON); } catch (e) { return null; }
}

function ealHeartbeat_(b) {
  const acc = String(b.account || 'demo'), now = ealNow_();
  const st = ealRows_('status').find(x => String(x.Account) === acc);
  ealWriteRow_('status', st ? st._row : null, {Account: acc, Login: b.login, Balance: b.balance, Equity: b.equity, Peak: b.peak, DD: b.dd,
                                              Positions: b.positions, Outbox: b.outbox, EATime: b.time, UpdatedAt: now, Caps: String(b.caps || '')});
  const day = now.slice(0, 10), d = ealRows_('daily');
  const today = d.find(x => String(x.Date).slice(0, 10) === day && String(x.Account) === acc);
  ealWriteRow_('daily', today ? today._row : null, {Date: day, Account: acc, Balance: b.balance, Equity: b.equity, Peak: b.peak, DD: b.dd});
  PropertiesService.getScriptProperties().setProperty('EA_LAST_HEARTBEAT_' + acc, String(Date.now()));
  return {success: true, config: ealConfigFor_(acc), reservations: ealWaiting_(acc, b.res_kinds), features: {tradeImage: 1}};
}

function ealTradeOpen_(b) {
  const now = ealNow_(), id = String(b.account) + ':' + String(b.ticket);
  const ex = ealRows_('trades').find(x => String(x.TradeID) === id);
  if (ex) {
    // 2026-12-19: the PC took back a position it had wrongly reported as closed (no exit recorded): show it as open again
    if (b.reopen && String(ex.Status) === 'CLOSED' && !String(ex.ExitTime || '').trim()) ealWriteRow_('trades', ex._row, Object.assign({}, ex, {Status: 'OPEN', UpdatedAt: now}));
    return {success: true, duplicate: true};
  }
  ealWriteRow_('trades', null, {TradeID: id, Account: b.account, Source: b.source || 'EA', EA: b.ea, Symbol: b.symbol, Direction: Number(b.side) === 1 ? 'BUY' : 'SELL',
    Ticket: b.ticket, SignalTime: b.signal_time, EntryTime: b.entry_time, EntryPrice: b.fill, SLPrice: b.sl, TPPrice: b.tp, Lot: b.lots,
    RiskJPY: b.risk_jpy, LotMult: b.mult, Weight: b.weight, Reason: b.reason, Note: b.note, Status: 'OPEN', CreatedAt: now, UpdatedAt: now,
    TargetPrice: b.price, Spread: b.spread, Slip: (b.price !== undefined && b.fill !== undefined && b.price !== '') ? Number(b.side) * (Number(b.fill) - Number(b.price)) : ''});
  if (String(b.source) === 'RES' && typeof resRecordOpen_ === 'function') { try { resRecordOpen_(b, id); } catch (e) { ealLog_({account: b.account, level: 'error', ea: b.ea, message: 'record: ' + e}); } }
  return {success: true};
}

function ealTradeClose_(b) {
  const id = String(b.account) + ':' + String(b.ticket), r = ealRows_('trades').find(x => String(x.TradeID) === id);
  if (!r) { ealLog_({account: b.account, level: 'warn', ea: b.ea, message: 'close for unknown ticket ' + b.ticket}); return {success: true, unknown: true}; }
  // 2026-12-19: no R from the PC (a position it took back has no risk amount): work it out from this row's own RiskJPY
  const noR = b.R === '' || b.R === null || b.R === undefined, risk = Number(r.RiskJPY);
  const R = (noR && b.profit !== '' && b.profit !== null && b.profit !== undefined && risk > 0) ? Number(b.profit) / risk : b.R;
  ealWriteRow_('trades', r._row, Object.assign({}, r, {ExitTime: b.exit_time, ExitPrice: b.exit, Profit: b.profit, R: R, Status: 'CLOSED', UpdatedAt: ealNow_()}));
  if (/^RES:/.test(String(r.EA)) && typeof resRecordClose_ === 'function') { try { resRecordClose_(r, b); } catch (e) { ealLog_({account: b.account, level: 'error', ea: r.EA, message: 'record: ' + e}); } }
  return {success: true};
}

function ealSignal_(b) {          // signals that were NOT traded (signal-only mode, stopped, min-lot skip): log only
  return ealLog_({account: b.account, level: 'signal', ea: b.ea, message: [b.symbol, Number(b.side) === 1 ? 'BUY' : 'SELL', b.price, 'SL ' + b.sl, b.status || ''].join(' ')});
}

function ealLog_(b) {
  const sh = ealSheet_('log');
  sh.getRange(sh.getLastRow() + 1, 1, 1, EAL_.log.length).setValues([[ealNow_(), b.account || '', b.level || 'info', b.ea || '', String(b.message || '').slice(0, 500)]]);
  if (Math.random() < 0.02) ealPruneLog_();
  return {success: true};
}

function ealPruneLog_() {
  const sh = ealSheet_('log'), n = sh.getLastRow(); if (n < 3) return;
  const cut = Utilities.formatDate(new Date(Date.now() - 90 * 864e5), 'Asia/Tokyo', 'yyyy-MM-dd');
  const t = sh.getRange(2, 1, n - 1, 1).getValues(); let k = 0;
  while (k < t.length && String(t[k][0]).slice(0, 10) < cut) k++;
  if (k > 0) sh.deleteRows(2, k);
}

function ealDashboard_(b) {
  const cfg = {}; ealRows_('config').forEach(r => { try { cfg[r.Account] = JSON.parse(r.ConfigJSON); } catch (e) {} });
  const status = {}; ealRows_('status').forEach(r => { delete r._row; status[r.Account] = r; });
  const res = ealRows_('res').filter(r => r.Status === 'WAIT' || String(r.UpdatedAt).slice(0, 10) >= Utilities.formatDate(new Date(Date.now() - 30 * 864e5), 'Asia/Tokyo', 'yyyy-MM-dd'))
    .map(r => { delete r._row; return r; });
  const cut14 = Utilities.formatDate(new Date(Date.now() - 14 * 864e5), 'Asia/Tokyo', 'yyyy-MM-dd');
  const alerts = ealRows_('alerts').filter(r => String(r.Time).slice(0, 10) >= cut14).slice(-150).map(r => { delete r._row; return r; });
  return {success: true, config: cfg, status: status, trades: ealGetTrades_({limit: b.limit || 300}).data, reservations: res, features: {resKind: 1, marks: 1, alerts: 1}, alerts: alerts,
          signals: ealSignals_(60),
          daily: ealRows_('daily').slice(-800).map(r => { delete r._row; return r; })};
}

/** EA PC (alerts.py): record the new discretionary alerts; returns the app's alert settings (demo config 'alerts'). */
function ealAlert_(b) {
  const sh = ealSheet_('alerts'), now = ealNow_(), xs = Array.isArray(b.alerts) ? b.alerts.slice(0, 200) : [];
  if (xs.length) {
    const have = new Set(ealRows_('alerts').slice(-3000).map(r => String(r.ID)));
    const rows = xs.filter(a => !have.has(String(a.id))).map(a => [String(a.id).slice(0, 150), a.jst || '', a.sym || '', Number(a.side) === 1 ? 'BUY' : 'SELL', a.kind || '', String(a.method || ''),
      a.line, a.price, a.atr, a.d1, a.h1, a.touch, String(a.born || '').slice(0, 16), now, String(a.pname || '').slice(0, 80), a.timing || '', String(a.met || '').slice(0, 500), a.n || 1]);
    if (rows.length) sh.getRange(sh.getLastRow() + 1, 1, rows.length, EAL_.alerts.length).setValues(rows);
  }
  if (Array.isArray(b.armed)) ealArmed_(b.armed);       // 2026-11-22: 「もうすぐエントリー」 per pair (only when the PC sends the list)
  let s = {on: true};                                  // profiles: none saved yet -> the PC uses its presets (alerts.py PRESETS)
  ealRows_('config').forEach(r => { if (String(r.Account) === 'demo') { try { const c = JSON.parse(r.ConfigJSON); if (c.alerts) s = Object.assign(s, c.alerts); } catch (e) {} } });
  return {success: true, settings: s};
}

/** 2026-11-22 (user): pairs where an alert is waiting only for the M15 turn (price came back to the line, the profile's conditions are
 *  met). Pairs column Armed = short text for the pair list (「↑ 手法2 H4砦 1.08500」, several joined by ' / '), ArmedAt = when.
 *  Pairs not in the list are cleared. Written only when something changed. */
function ealArmed_(xs) {
  const sh = SpreadsheetApp.openById(SPREADSHEET_ID).getSheetByName(PAIRS_SHEET);
  const v = sh.getDataRange().getValues(), h = v[0].map(x => String(x).trim());
  const need = ['Armed', 'ArmedAt'].filter(k => h.indexOf(k) < 0);
  if (need.length) { sh.getRange(1, h.length + 1, 1, need.length).setValues([need]); need.forEach(k => { h.push(k); v.forEach((r, i) => { if (i) r.push(''); }); }); }
  const pc = h.indexOf('PairName（元）') >= 0 ? h.indexOf('PairName（元）') : h.indexOf('PairName'), ca = h.indexOf('Armed'), ct = h.indexOf('ArmedAt');
  const by = {}; xs.forEach(x => { const k = String(x.sym || '').toUpperCase(); (by[k] = by[k] || []).push(String(x.text || '').slice(0, 80)); });
  const now = ealNow_(); let changed = false;
  for (let i = 1; i < v.length; i++) {
    const t = (by[String(v[i][pc]).trim().toUpperCase()] || []).join(' / ').slice(0, 300);
    if (String(v[i][ca] || '') !== t) { v[i][ca] = t; v[i][ct] = t ? now : ''; changed = true; }
  }
  if (!changed) return;
  [ca, ct].forEach(c => { const rg = sh.getRange(2, c + 1, v.length - 1, 1); rg.setNumberFormat('@'); rg.setValues(v.slice(1).map(r => [r[c]])); });
  pairsCacheClear_();
}

/** EA PC (alerts window, once an hour): Dow trend arrows per pair (mt5_ea/live/pair_env.py, 2026-11-21).
 *  Pairs Auto_M1..Auto_H1 always hold the latest automatic arrow; the pair's own M1..H1 (what the app shows and the trader
 *  can correct) is overwritten only when the automatic arrow changes, so a correction stays until the market itself moves.
 *  確認日時 is not touched: 「データを送信」 still records only the pairs the trader saved. */
const EAL_ENV_TF_ = ['M1', 'W1', 'D1', 'H4', 'H1'];
function ealPairEnv_(b) {
  const xs = Array.isArray(b.pairs) ? b.pairs : [];
  const sh = SpreadsheetApp.openById(SPREADSHEET_ID).getSheetByName(PAIRS_SHEET);
  const v = sh.getDataRange().getValues(), h = v[0].map(x => String(x).trim());
  const pc0 = h.indexOf('PairName（元）') >= 0 ? h.indexOf('PairName（元）') : h.indexOf('PairName');
  const names = v.slice(1).map(r => String(r[pc0] || '').trim()).filter(String);   // 2026-11-22: the PC asks which pairs the app has
  if (!xs.length) return {success: true, changed: 0, names: names};
  const need = EAL_ENV_TF_.map(k => 'Auto_' + k).concat(['AutoAt']).filter(k => h.indexOf(k) < 0);
  if (need.length) { sh.getRange(1, h.length + 1, 1, need.length).setValues([need]); need.forEach(k => { h.push(k); v.forEach((r, i) => { if (i) r.push(''); }); }); }
  const pc = h.indexOf('PairName（元）') >= 0 ? h.indexOf('PairName（元）') : h.indexOf('PairName');
  const by = {}; xs.forEach(x => { by[String(x.pair || '')] = x; });
  const ok = a => a === '↑' || a === '↓' || a === '→', now = ealNow_();
  let changed = 0; const log = [];
  const cols = EAL_ENV_TF_.concat(EAL_ENV_TF_.map(k => 'Auto_' + k), ['AutoAt']).map(k => h.indexOf(k));
  for (let i = 1; i < v.length; i++) {
    const x = by[String(v[i][pc]).trim()];
    if (!x) continue;
    EAL_ENV_TF_.forEach(k => {
      const a = String(x[k] || ''), ia = h.indexOf('Auto_' + k), im = h.indexOf(k);
      if (!ok(a)) return;
      if (String(v[i][ia]) !== a) { v[i][ia] = a; log.push([now, String(v[i][pc]).trim(), k, a]); if (im >= 0 && String(v[i][im]) !== a) { v[i][im] = a; changed++; } }
    });
    v[i][h.indexOf('AutoAt')] = now;
  }
  cols.forEach(c => { if (c >= 0) { const rg = sh.getRange(2, c + 1, v.length - 1, 1); if (c === h.indexOf('AutoAt')) rg.setNumberFormat('@'); rg.setValues(v.slice(1).map(r => [r[c]])); } });
  if (log.length) {                       // 2026-11-22: every change of an automatic arrow, so a trade can get the arrows of its entry time
    const ss = SpreadsheetApp.openById(SPREADSHEET_ID); let lg = ss.getSheetByName('Pair_Auto_Log');
    if (!lg) { lg = ss.insertSheet('Pair_Auto_Log'); lg.getRange(1, 1, 1, 4).setValues([['At', 'Pair', 'TF', 'Arrow']]); lg.setFrozenRows(1); }
    const rg = lg.getRange(lg.getLastRow() + 1, 1, log.length, 4); rg.setNumberFormat('@'); rg.setValues(log);
  }
  pairsCacheClear_();
  try { CacheService.getScriptCache().remove('hybrid_config_v2'); } catch (e) {}
  return {success: true, changed: changed, names: names};
}

/** EA PC (read only): everything the one-click report needs (mt5_ea/live/report.py, 2026-11-21). */
function ealReportData_(b) {
  const strip = rows => rows.map(r => { delete r._row; return r; });
  const cfg = {}; ealRows_('config').forEach(r => { try { cfg[r.Account] = JSON.parse(r.ConfigJSON); } catch (e) {} });
  const p = PropertiesService.getScriptProperties();
  let rk = p.getProperty('REPORT_KEY');
  if (!rk) { rk = Utilities.getUuid().replace(/-/g, ''); p.setProperty('REPORT_KEY', rk); }
  return {success: true, trades: strip(ealRows_('trades')), daily: strip(ealRows_('daily')), config: cfg, repmarks: strip(ealRows_('repmarks')), reportKey: rk,
          manual: ealManualTrades_()};
}

/** 2026-11-22: the trader's own closed trades (Trades sheet, not EA) for the report's 裁量 page. Only the fields the page reads. */
function ealManualTrades_() {
  if (typeof getEntries !== 'function') return [];
  const F = ['EntryID', 'EntryDate', 'EntryTime', 'ExitDate', 'PairName', 'PairName（元）', 'Direction', 'ステータス', 'DowRule', 'Lot', '損益', 'StopLossPips',
             '実取得pips', '実リスクリワード', 'ルール準拠pips', 'ルール準拠損益', 'エントリー振り返り', '決済振り返り', '勝敗', 'Source', 'TradeType',
             '計画エントリー', 'エントリースコア', '時間帯'];
  try {
    return (getEntries() || []).filter(e => String(e['ステータス'] || '').indexOf('決済') >= 0 && !/EA/i.test(String(e.Source || e.TradeType || '')))
      .map(e => { const o = {}; F.forEach(k => { if (e[k] !== undefined && e[k] !== '') o[k] = e[k] instanceof Date ? Utilities.formatDate(e[k], 'Asia/Tokyo', k === 'EntryTime' ? 'HH:mm' : 'yyyy/MM/dd') : e[k]; }); return o; });
  } catch (e) { return []; }
}

/** 2026-11-22 (user): the weekly report on the phone. The PC sends the finished HTML (report.py); it is kept as ONE private Drive
 *  file (overwritten each time, never shared) and served by doGet ?action=report&k=<view key> (Code.gs), so one bookmarked URL
 *  always shows the newest report. The key is made once and returned to the PC, which prints the URL. */
// 2026-11-22: parts. 'html' (b.html64): the whole page (doGet ?action=report). 'main' / 'pairs' (b.data64): the report's data as JSON,
// read by the app's report.html (no Google banner, faster); 'pairs' = the all-pairs charts, loaded only when that tab opens.
const EAL_REPORT_PART_ = {html: ['REPORT_FILE_ID', 'EA_report_latest.html', 'text/html'], main: ['REPORT_MAIN_ID', 'EA_report_main.json', 'application/json'],
                          pairs: ['REPORT_PAIRS_ID', 'EA_report_pairs.json', 'application/json']};
function ealReportUpload_(b) {
  const p = PropertiesService.getScriptProperties(), token = ScriptApp.getOAuthToken(), part = EAL_REPORT_PART_[String(b.part || 'html')];
  if (!part) throw new Error('unknown part');
  const blob = Utilities.newBlob(Utilities.base64Decode(String(b.html64 || b.data64 || '')), part[2], part[1]);
  if (!blob.getBytes().length) throw new Error('empty report');
  let id = p.getProperty(part[0]), ok = false;
  if (id) {                                                           // overwrite the same file
    const r = UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files/' + id + '?uploadType=media',
      {method: 'patch', contentType: part[2], payload: blob.getBytes(), headers: {Authorization: 'Bearer ' + token}, muteHttpExceptions: true});
    ok = r.getResponseCode() < 300;
  }
  if (!ok) {                                                          // first time (or the file was deleted): a new private file
    const boundary = 'rep_' + Utilities.getUuid().replace(/-/g, '');
    const head = '--' + boundary + '\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n' + JSON.stringify({name: part[1], mimeType: part[2]})
      + '\r\n--' + boundary + '\r\nContent-Type: ' + part[2] + '\r\n\r\n';
    const body = Utilities.newBlob(head).getBytes().concat(blob.getBytes()).concat(Utilities.newBlob('\r\n--' + boundary + '--').getBytes());
    const r = UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart',
      {method: 'post', contentType: 'multipart/related; boundary=' + boundary, payload: body, headers: {Authorization: 'Bearer ' + token}, muteHttpExceptions: true});
    const j = JSON.parse(r.getContentText() || '{}'); if (!j.id) throw new Error('Drive: ' + r.getContentText().slice(0, 200));
    id = j.id; p.setProperty(part[0], id);
  }
  let k = p.getProperty('REPORT_VIEW_KEY');
  if (!k) { k = Utilities.getUuid().replace(/-/g, ''); p.setProperty('REPORT_VIEW_KEY', k); }
  p.setProperty('REPORT_UPLOADED_AT', ealNow_());
  return {success: true, viewKey: k, bytes: blob.getBytes().length};
}
// ---------------------------------------------------------------- the report's charts, one file per pair (2026-11-30)
// Script property PAIR_FILES = {SYM: {id, at}}; CHART_REQ = ['EURUSD', 'ALL', ...] waiting for the PC; CHART_REQ_PC_AT = the PC's last look.
function ealPairFiles_() { try { return JSON.parse(PropertiesService.getScriptProperties().getProperty('PAIR_FILES') || '{}'); } catch (e) { return {}; } }
function ealPairChartUpload_(b) {
  const p = PropertiesService.getScriptProperties(), sym = String(b.sym || '').toUpperCase().replace(/[^A-Z0-9.#_-]/g, ''), token = ScriptApp.getOAuthToken();
  if (!sym) throw new Error('no symbol');
  const bytes = Utilities.base64Decode(String(b.data64 || '')); if (!bytes.length) throw new Error('empty');
  const files = ealPairFiles_(); let id = files[sym] && files[sym].id, ok = false;
  if (id) ok = UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files/' + id + '?uploadType=media',
    {method: 'patch', contentType: 'application/json', payload: bytes, headers: {Authorization: 'Bearer ' + token}, muteHttpExceptions: true}).getResponseCode() < 300;
  if (!ok) {
    const bd = 'pc_' + Utilities.getUuid().replace(/-/g, '');
    const head = '--' + bd + '\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n' + JSON.stringify({name: 'EA_pair_' + sym + '.json', mimeType: 'application/json'})
      + '\r\n--' + bd + '\r\nContent-Type: application/json\r\n\r\n';
    const body = Utilities.newBlob(head).getBytes().concat(bytes).concat(Utilities.newBlob('\r\n--' + bd + '--').getBytes());
    const r = UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart',
      {method: 'post', contentType: 'multipart/related; boundary=' + bd, payload: body, headers: {Authorization: 'Bearer ' + token}, muteHttpExceptions: true});
    const j = JSON.parse(r.getContentText() || '{}'); if (!j.id) throw new Error('Drive: ' + r.getContentText().slice(0, 200));
    id = j.id;
  }
  const f = ealPairFiles_(); f[sym] = {id: id, at: ealNow_()}; p.setProperty('PAIR_FILES', JSON.stringify(f));   // the router holds the lock
  return {success: true};
}
function ealChartRequest_(b) {
  const p = PropertiesService.getScriptProperties(), lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    let q = []; try { q = JSON.parse(p.getProperty('CHART_REQ') || '[]'); } catch (e) {}
    const s = String(b.sym || '').toUpperCase(); if (s && q.indexOf(s) < 0) q.push(s);
    p.setProperty('CHART_REQ', JSON.stringify(q.slice(-60)));
    return {success: true, waiting: q, pcAt: p.getProperty('CHART_REQ_PC_AT') || ''};
  } finally { lock.releaseLock(); }
}
function ealChartReqTake_() {
  const p = PropertiesService.getScriptProperties(); let q = []; try { q = JSON.parse(p.getProperty('CHART_REQ') || '[]'); } catch (e) {}   // the router holds the lock
  if (q.length) p.setProperty('CHART_REQ', '[]'); p.setProperty('CHART_REQ_PC_AT', ealNow_()); return {success: true, pairs: q};
}
/** doGet ?action=pairIndex&k=...: {files: {SYM: at}, waiting, pcAt}; ?action=pairChart&k=...&sym=...: that pair's chart file. */
function ealPairData_(q) {
  const p = PropertiesService.getScriptProperties(), k = p.getProperty('REPORT_VIEW_KEY');
  const out = o => ContentService.createTextOutput(typeof o === 'string' ? o : JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
  if (!k || String(q.k || '') !== k) return out({success: false, error: 'key'});
  const files = ealPairFiles_();
  if (q.action === 'pairIndex') { const f = {}; Object.keys(files).forEach(s => f[s] = files[s].at);
    let w = []; try { w = JSON.parse(p.getProperty('CHART_REQ') || '[]'); } catch (e) {}
    return out({success: true, files: f, waiting: w, pcAt: p.getProperty('CHART_REQ_PC_AT') || ''}); }
  const e = files[String(q.sym || '').toUpperCase()]; if (!e) return out({success: false, error: 'no file'});
  const r = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + e.id + '?alt=media', {headers: {Authorization: 'Bearer ' + ScriptApp.getOAuthToken()}, muteHttpExceptions: true});
  return r.getResponseCode() < 300 ? out(r.getContentText('UTF-8')) : out({success: false, error: 'drive ' + r.getResponseCode()});
}
/** doGet ?action=reportData&k=...&part=main|pairs: the report's data for the app's report.html (JSON; wrong key: an error object). */
function ealReportData2_(q) {
  const p = PropertiesService.getScriptProperties(), k = p.getProperty('REPORT_VIEW_KEY'), part = EAL_REPORT_PART_[String(q.part || 'main')];
  const out = o => ContentService.createTextOutput(typeof o === 'string' ? o : JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
  if (!k || String(q.k || '') !== k) return out({success: false, error: 'key'});
  const id = part && part[2] === 'application/json' ? p.getProperty(part[0]) : '';
  if (!id) return out({success: false, error: 'not made yet'});
  const r = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + id + '?alt=media', {headers: {Authorization: 'Bearer ' + ScriptApp.getOAuthToken()}, muteHttpExceptions: true});
  return r.getResponseCode() < 300 ? out(r.getContentText('UTF-8')) : out({success: false, error: 'drive ' + r.getResponseCode()});
}
/** doGet ?action=report&k=...: the newest report as a page (phone browser). Wrong / missing key: a short message only. */
function ealReportView_(q) {
  const p = PropertiesService.getScriptProperties(), k = p.getProperty('REPORT_VIEW_KEY'), id = p.getProperty('REPORT_FILE_ID');
  if (!k || String(q.k || '') !== k || !id) return HtmlService.createHtmlOutput('<p style="font-family:sans-serif">レポートの URL が違うか、まだ作られていません。</p>');
  const r = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + id + '?alt=media', {headers: {Authorization: 'Bearer ' + ScriptApp.getOAuthToken()}, muteHttpExceptions: true});
  if (r.getResponseCode() >= 300) return HtmlService.createHtmlOutput('<p style="font-family:sans-serif">レポートを読めませんでした（' + r.getResponseCode() + '）。PC でもう一度作ってください。</p>');
  return HtmlService.createHtmlOutput(r.getContentText('UTF-8')).setTitle('EA 成績レポート')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1').setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

/** Report page: the trader's mark / lines on one trade. kind 'trade' = a live trade (EA_Trades, same columns as the app);
 *  kind 'bt' = a backtest-only trade (missed entry) -> EA_ReportMarks by ID (EA|time|side). Only the given fields change. */
function ealReportMark_(b) {
  const f = b.fields || {}, up = {};
  if (f.verdict !== undefined) up.Verdict = ealVerdict_(f.verdict);
  if (f.tags !== undefined) up.Tags = ealTags_(f.tags);
  if (f.comment !== undefined) up.Comment = String(f.comment || '').slice(0, 2000);
  if (f.exitVerdict !== undefined) up.ExitVerdict = ['good', 'early', 'late', 'tight', 'wide'].indexOf(String(f.exitVerdict)) >= 0 ? String(f.exitVerdict) : '';
  if (f.exitTags !== undefined) up.ExitTags = ealTags_(f.exitTags);
  if (b.kind === 'bt') {
    const id = String(b.id || '').slice(0, 120); if (!id) throw new Error('no id');
    const r = ealRows_('repmarks').find(x => String(x.ID) === id);
    if (f.lines !== undefined) { ealLineLog_(id, r ? r.Lines : '', f.lines); up.Lines = ealLinesFit_(id, b.symbol, f.lines); }
    ealWriteRow_('repmarks', r ? r._row : null, Object.assign({ID: id, Account: b.account || '', EA: b.ea || '', Symbol: b.symbol || '', Direction: b.direction || '', Time: b.time || ''}, r || {}, up, {UpdatedAt: ealNow_()}));
    return {success: true};
  }
  const r = ealRows_('trades').find(x => String(x.TradeID) === String(b.tradeId));
  if (f.lines !== undefined) { ealLineLog_('TRADE|' + b.tradeId, r ? r.Lines : '', f.lines); up.Lines = ealLinesFit_('TRADE|' + b.tradeId, '', f.lines); }
  if (!r) throw new Error('trade not found');
  if (up.Verdict !== undefined || up.Tags !== undefined || up.Comment !== undefined) up.CommentAt = ealNow_();
  ealWriteRow_('trades', r._row, Object.assign({}, r, up));
  return {success: true};
}

/** 2026-11-22 (user): the report's lines grow every week (entry-wish marks, lines, deletions). Nothing is lost and the cell stays light:
 *  a line deleted more than 7 days ago moves to the sheet EA_ReportLinesLog (pair, kind, made, deleted, the line itself) and leaves
 *  the cell; when the cell would still be over 45,000 characters the oldest deleted lines move first. Live lines are never moved:
 *  if they alone are too many, the save is refused with a message (before, the text was cut and the whole cell could break). */
const EAL_LINES_LOG_ = 'EA_ReportLinesLog', EAL_LINES_MAX_ = 45000, EAL_LINES_KEEP_DEL_DAYS_ = 7;
// ---------------------------------------------------------------- the line log (2026-11-30, user: "keep how I saw it then")
// Every save compares the objects with the saved ones by their id and appends one row per change to EA_LineLog:
// Time, Scope ('PAIR|EURUSD' / 'TRADE|<TradeID>' / 'ENTRY|<EntryID>' / a missed entry's id), ObjId, Action (add / move / note / del), Obj (JSON).
// Never rewritten; the report / trade chart read it back for 「📅 この日の線で見る」.
const EAL_LINELOG_ = ['Time', 'Scope', 'ObjId', 'Action', 'Obj'];
function ealLineLog_(scope, oldLines, newLines) {
  try {
    let old = oldLines; if (typeof old === 'string') { try { old = JSON.parse(old || '[]'); } catch (e) { old = []; } }
    const om = {}; (Array.isArray(old) ? old : []).forEach(l => { if (l && l.id) om[l.id] = l; });
    const strip = l => { const o = Object.assign({}, l); delete o.at2; return JSON.stringify(o); }, now = ealNow_(), rows = [], seen = {};
    (Array.isArray(newLines) ? newLines : []).forEach(l => {
      if (!l || !l.id) return; seen[l.id] = 1; const o = om[l.id];
      if (!o) { if (!(l.src === 'ea' && !l.moved && !l.del)) rows.push([now, scope, l.id, l.del ? 'del' : 'add', JSON.stringify(l)]); return; }
      if (strip(o) === strip(l)) return;
      const act = l.del && !o.del ? 'del' : (JSON.stringify(Object.assign({}, o, {note: '', at2: ''})) === JSON.stringify(Object.assign({}, l, {note: '', at2: ''})) ? 'note' : 'move');
      rows.push([now, scope, l.id, act, JSON.stringify(l)]);
    });
    Object.keys(om).forEach(id => { if (!seen[id] && !om[id].del) rows.push([now, scope, id, 'del', JSON.stringify(om[id])]); });
    if (!rows.length) return;
    const ss = SpreadsheetApp.openById(SPREADSHEET_ID); let sh = ss.getSheetByName('EA_LineLog');
    if (!sh) { sh = ss.insertSheet('EA_LineLog'); sh.getRange(1, 1, 1, EAL_LINELOG_.length).setValues([EAL_LINELOG_]); sh.setFrozenRows(1); }
    sh.getRange(sh.getLastRow() + 1, 1, rows.length, EAL_LINELOG_.length).setValues(rows.map(r => r.map(v => String(v).slice(0, 45000))));
  } catch (e) { console.warn('line log: ' + e); }      // the log never stops a save
}
/** the log of one scope: [{at, id, act, o}] oldest first */
function ealLineLogRead_(scope) {
  const sh = SpreadsheetApp.openById(SPREADSHEET_ID).getSheetByName('EA_LineLog'); if (!sh || sh.getLastRow() < 2) return [];
  const v = sh.getRange(2, 1, sh.getLastRow() - 1, EAL_LINELOG_.length).getValues(), out = [];
  v.forEach(r => { if (String(r[1]) !== scope) return; let o = null; try { o = JSON.parse(r[4]); } catch (e) {}
    out.push({at: r[0] instanceof Date ? Utilities.formatDate(r[0], 'Asia/Tokyo', 'yyyy-MM-dd HH:mm') : String(r[0]), id: String(r[2]), act: String(r[3]), o: o}); });
  return out;
}
function ealLinesFit_(id, sym, lines) {
  let ls = (Array.isArray(lines) ? lines : []).filter(l => l && typeof l === 'object');
  const ms = s => { const d = new Date(String(s || '').replace(' ', 'T') + ':00+09:00'); return isNaN(d) ? 0 : d.getTime(); };
  const cut = Date.now() - EAL_LINES_KEEP_DEL_DAYS_ * 864e5, out = [];
  ls = ls.filter(l => { if (l.del && ms(l.del) && ms(l.del) < cut) { out.push(l); return false; } return true; });
  let js = JSON.stringify(ls);
  if (js.length > EAL_LINES_MAX_) {                                   // still too long: the oldest deleted ones go too
    const dels = ls.filter(l => l.del).sort((a, b) => ms(a.del) - ms(b.del));
    while (js.length > EAL_LINES_MAX_ && dels.length) { const l = dels.shift(); out.push(l); ls = ls.filter(x => x !== l); js = JSON.stringify(ls); }
  }
  if (js.length > EAL_LINES_MAX_) throw new Error('線が多すぎて保存できません（' + ls.length + ' 本）。古い線をいくつか消してください');
  if (out.length) {
    const ss = SpreadsheetApp.openById(SPREADSHEET_ID); let sh = ss.getSheetByName(EAL_LINES_LOG_);
    const H = ['ArchivedAt', 'ID', 'Symbol', 'Type', 'Kind', 'TF', 'Made', 'Deleted', 'Price', 'Line'];
    if (!sh) { sh = ss.insertSheet(EAL_LINES_LOG_); sh.getRange(1, 1, 1, H.length).setValues([H]); sh.setFrozenRows(1); }
    const key = l => [l.eid || '', l.at || '', l.type || '', l.t1 || '', l.del || ''].join('|');
    const have = {}; if (sh.getLastRow() > 1) sh.getRange(2, 1, sh.getLastRow() - 1, H.length).getValues().forEach(r => { if (String(r[1]) === id) { try { have[key(JSON.parse(r[9]))] = 1; } catch (e) {} } });
    const now = ealNow_(), rows = out.filter(l => !have[key(l)]).map(l => [now, id, sym || '', l.type || '', l.kind || l.src || '', l.tf || '', l.at || '', l.del || '', l.p1 == null ? '' : l.p1, JSON.stringify(l)]);
    if (rows.length) { const rg = sh.getRange(sh.getLastRow() + 1, 1, rows.length, H.length); rg.setNumberFormat('@'); rg.setValues(rows); }
  }
  return js;
}

function ealGetTrades_(b) {
  const rows = ealRows_('trades'), lim = Number(b.limit || 300);
  return {success: true, data: rows.slice(-lim).map(r => { delete r._row; return r; })};
}

/** EA PC: the entry / exit chart (PNG, base64) of one trade -> Google Drive (same as the app's images), link in EA_Trades. */
function ealTradeImage_(b) {
  const id = String(b.account) + ':' + String(b.ticket), r = ealRows_('trades').find(x => String(x.TradeID) === id);
  if (!r) throw new Error('trade not found: ' + id);
  const up = uploadImage(String(b.png || ''), 'EA_' + id.replace(':', '_') + '_' + (b.kind === 'exit' ? 'exit' : 'entry') + '.png', 'image/png');
  if (!up || !up.success) throw new Error('upload failed: ' + (up && up.error));
  const url = 'https://drive.google.com/file/d/' + up.fileId + '/view';
  const fresh = ealRows_('trades').find(x => String(x.TradeID) === id);          // re-read: the upload took a moment
  ealWriteRow_('trades', fresh._row, Object.assign({}, fresh, b.kind === 'exit' ? {ExitImage: url} : {EntryImage: url}));
  return {success: true, url: url};
}

/** App: the trader's comment on one EA trade (open or closed). The EA never writes this column. */
function ealTradeComment_(b) {
  const r = ealRows_('trades').find(x => String(x.TradeID) === String(b.tradeId));
  if (!r) throw new Error('trade not found');
  const upd = {Comment: String(b.comment || '').slice(0, 2000), CommentAt: ealNow_()};
  if (b.verdict !== undefined) upd.Verdict = ealVerdict_(b.verdict);
  if (b.tags !== undefined) upd.Tags = ealTags_(b.tags);
  if (b.exitVerdict !== undefined) upd.ExitVerdict = ['good', 'early', 'late', 'tight', 'wide'].indexOf(String(b.exitVerdict)) >= 0 ? String(b.exitVerdict) : '';
  if (b.exitTags !== undefined) upd.ExitTags = ealTags_(b.exitTags);
  if (b.exitImage !== undefined) upd.ExitWantImage = String(b.exitImage || '').slice(0, 500);
  ealWriteRow_('trades', r._row, Object.assign({}, r, upd));
  return {success: true};
}

/** App: leave one EA trade out of every result (a wrong lot, a test order ...), or count it again. The row stays in EA_Trades. */
function ealTradeExclude_(b) {
  const r = ealRows_('trades').find(x => String(x.TradeID) === String(b.tradeId));
  if (!r) throw new Error('trade not found');
  const ex = b.exclude ? (ealNow_() + ' ' + String(b.reason || '').slice(0, 200)).trim() : '';
  ealWriteRow_('trades', r._row, Object.assign({}, r, {Excluded: ex}));
  return {success: true, excluded: ex};
}

/** The trader's mark: 'ok' (OK) / 'ng' (入らない方がいい) / 'maybe' (迷う) / '' (none); tags joined by commas. */
function ealVerdict_(v) { v = String(v || ''); return ['ok', 'ng', 'maybe'].indexOf(v) >= 0 ? v : ''; }
function ealTags_(t) { return (Array.isArray(t) ? t : String(t || '').split(',')).map(x => String(x).trim()).filter(Boolean).slice(0, 10).join(',').slice(0, 300); }

/** Signals that were not traded (EA_Log level 'signal', last `days` days), with the trader's marks (EA_SignalMarks). */
function ealSignals_(days) {
  const cut = Utilities.formatDate(new Date(Date.now() - days * 864e5), 'Asia/Tokyo', 'yyyy-MM-dd');
  const marks = {}; ealRows_('sigmarks').forEach(r => { marks[String(r.SigID)] = r; });
  const sh = ealSheet_('log'), n = sh.getLastRow(); if (n < 2) return [];
  return sh.getRange(2, 1, n - 1, EAL_.log.length).getValues().filter(r => r[2] === 'signal' && String(r[0]).slice(0, 10) >= cut).map(r => {
    const time = r[0] instanceof Date ? Utilities.formatDate(r[0], 'Asia/Tokyo', 'yyyy-MM-dd HH:mm') + '+09:00' : String(r[0]);
    const p = String(r[4] || '').split(' '), id = time + '|' + r[1] + '|' + r[3], m = marks[id] || {};
    return {SigID: id, Time: time, Account: r[1], EA: r[3], Symbol: p[0] || '', Direction: p[1] || '', Price: p[2] || '', SL: p[4] || '',
            Status: p.slice(5).join(' '), Verdict: m.Verdict || '', Tags: m.Tags || '', Comment: m.Comment || ''};
  });
}

/** App: mark a signal that was not traded. The signal's details are copied, so the mark outlives the 90-day log. */
function ealSignalMark_(b) {
  const id = String(b.sigId || ''); if (!id) throw new Error('sigId required');
  const old = ealRows_('sigmarks').find(x => String(x.SigID) === id), s = b.signal || {};
  ealWriteRow_('sigmarks', old ? old._row : null, Object.assign({}, old || {}, {SigID: id, Account: s.Account || (old && old.Account) || '', EA: s.EA || (old && old.EA) || '',
    Symbol: s.Symbol || (old && old.Symbol) || '', Direction: s.Direction || (old && old.Direction) || '', Price: s.Price || (old && old.Price) || '',
    SL: s.SL || (old && old.SL) || '', Status: s.Status || (old && old.Status) || '', SignalTime: s.Time || (old && old.SignalTime) || '',
    Verdict: ealVerdict_(b.verdict), Tags: ealTags_(b.tags), Comment: String(b.comment || '').slice(0, 2000), UpdatedAt: ealNow_()}));
  return {success: true};
}

function ealSaveConfig_(b) {
  const acc = String(b.account || 'demo');
  if (!b.config || typeof b.config !== 'object') throw new Error('config required');
  const r = ealRows_('config').find(x => String(x.Account) === acc);
  ealWriteRow_('config', r ? r._row : null, {Account: acc, ConfigJSON: JSON.stringify(b.config), UpdatedAt: ealNow_()});
  return {success: true};
}

/** EA PC: Telegram emergency stop -> the app shows 全体停止 too. */
function ealStop_(b) {
  const acc = String(b.account || 'demo'), cfg = ealConfigFor_(acc) || {};
  cfg.running = false;
  const r = ealRows_('config').find(x => String(x.Account) === acc);
  ealWriteRow_('config', r ? r._row : null, {Account: acc, ConfigJSON: JSON.stringify(cfg), UpdatedAt: ealNow_()});
  ealLog_({account: acc, level: 'warn', message: 'Telegram で停止'});
  return {success: true};
}

// ---------- reservations (予約エントリー)
// signal-only reservations go only to an EA PC that knows them (res_kinds): an older PC would place them as orders
function ealWaiting_(acc, kinds) {
  return ealRows_('res').filter(r => r.Status === 'WAIT' && String(r.Account) === String(acc) && (kinds || String(r.Kind || '') !== 'SIGNAL'))
    .map(r => { delete r._row; return r; });
}
function ealResList_(b) { return {success: true, reservations: ealWaiting_(String(b.account || 'demo'), b.res_kinds)}; }

function ealResFilled_(b) {
  const r = ealRows_('res').find(x => String(x.ResID) === String(b.res_id));
  if (!r) return {success: true, unknown: true};
  // FILLED (an order) or SIGNALED (a signal-only reservation sent its signal to Telegram)
  ealWriteRow_('res', r._row, Object.assign({}, r, {Status: b.status === 'SIGNALED' ? 'SIGNALED' : 'FILLED', TradeID: b.trade_id || '', UpdatedAt: ealNow_()}));
  return {success: true};
}

/** App: op = 'create' (fields below) or 'cancel' (resId). */
function ealResSave_(b) {
  const now = ealNow_();
  if (b.op === 'cancel') {
    const r = ealRows_('res').find(x => String(x.ResID) === String(b.resId));
    if (!r) throw new Error('reservation not found');
    if (r.Status !== 'WAIT') return {success: true, status: r.Status};
    ealWriteRow_('res', r._row, Object.assign({}, r, {Status: 'CANCEL', UpdatedAt: now}));
    return {success: true, status: 'CANCEL'};
  }
  const sym = String(b.symbol || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (!sym) throw new Error('symbol required');
  const dir = String(b.direction || '').toUpperCase(); if (dir !== 'BUY' && dir !== 'SELL') throw new Error('direction BUY or SELL');
  const trig = String(b.trigger || 'M15').toUpperCase() === 'H1' ? 'H1' : 'M15';
  const mode = ['pct', 'jpy', 'lot'].indexOf(b.lotMode) >= 0 ? b.lotMode : 'pct';
  const id = 'R' + Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyMMddHHmmss') + Math.floor(Math.random() * 90 + 10);
  const row = {ResID: id, Account: String(b.account || 'demo'), Symbol: sym, Direction: dir, Trigger: trig, SLPrice: b.sl || '', TPPrice: b.tp || '',
               LotMode: mode, LotValue: Number(b.lotValue) || 0, Status: 'WAIT', TradeID: '', Note: String(b.note || '').slice(0, 300), CreatedAt: now, UpdatedAt: now,
               SLMode: ['stoch', 'm15ma200', 'h1ma75', 'h1ma200'].indexOf(b.slMode) >= 0 ? b.slMode : 'stoch',
               Kind: String(b.kind || '').toUpperCase() === 'SIGNAL' ? 'SIGNAL' : 'ENTRY'};   // SIGNAL = Telegram only, no order
  ealWriteRow_('res', null, row);
  return {success: true, reservation: row};
}

/** Hourly time trigger (add in the editor: Triggers > eaWatchdog, every hour). Telegram once when an EA PC stopped
 * sending heartbeats for over 2 hours, and once when it comes back. Needs Script properties TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID. */
// Backtest per EA (research, R after costs): win %, average R, PF. Same numbers as the app (ea_live.js BT).
// [expected average R, spread of one trade's R]: the EA's own backtest average with >= 30 backtest trades, else its family's (2026-11-20)
const EAL_EXP_ = {"T2@EURUSD":[0.533,1.94],"T@US30":[0.304,1.94],"C@EURUSD":[0.461,1.7],"C@USDJPY":[0.373,1.7],"CA@AUDJPY":[0.248,1.7],"J2@USDJPY":[0.565,2.58],"S@XAUUSD":[0.498,3.52],"S@BTCUSD":[0.581,3.52],"Q@XAUUSD":[0.545,2.67],"Q@XAGUSD":[0.512,2.67],"Q@BTCUSD":[0.728,2.67],"Q@AUDJPY":[0.683,2.67],"DS@JP225":[0.255,1.71],"DS@US500":[0.259,1.71],"DS@XAUUSD":[0.27,1.71],"P@XAUUSD":[0.95,2.23],"P@EURUSD":[0.373,2.23],"P@USDJPY":[0.266,2.23],"P@US500":[0.254,2.23],"P@US100":[0.298,2.23],"IX@US30":[0.143,1.09],"IX@US500":[0.144,1.09],"IX@US100":[0.331,1.09],"IX@JP225":[0.311,1.09],"DL@EURUSD":[0.249,1.19],"DL@USDJPY":[0.322,1.19],"HL@EURUSD":[1.32,3.77],"DB@EURUSD":[1.02,3.41],"DC@EURUSD":[1.02,3.41],"DW@EURUSD":[0.462,3.41],"DW@USDJPY":[1.02,3.41],"DB@AUDJPY":[1.02,3.41],"DC@AUDJPY":[1.02,3.41],"DW@AUDJPY":[1.02,3.41],"DB@EURJPY":[1.02,3.41],"DC@EURJPY":[1.02,3.41],"DW@EURJPY":[0.528,3.41],"DB@GBPJPY":[1.02,3.41],"DC@GBPJPY":[1.02,3.41],"DW@GBPJPY":[1.123,3.41],"DB@GBPUSD":[1.02,3.41],"DC@GBPUSD":[1.02,3.41],"DW@GBPUSD":[1.411,3.41],"DB@AUDUSD":[1.02,3.41],"DC@AUDUSD":[1.02,3.41],"DW@AUDUSD":[1.02,3.41],"DR@EURUSD":[1.01,3.35],"DR@GBPUSD":[1.01,3.35],"DR@USDCHF":[1.01,3.35],"DR@USDCAD":[1.01,3.35],"DR@AUDUSD":[1.01,3.35],"DR@EURJPY":[1.01,3.35],"DR@GBPJPY":[1.01,3.35],"DR@CADJPY":[1.01,3.35],"DR@CHFJPY":[1.01,3.35],"DR@AUDJPY":[1.01,3.35],"DR@US30":[1.01,3.35],"DR@US500":[1.01,3.35],"DR@US100":[1.01,3.35],"DR@JP225":[1.01,3.35],"DR@XAUUSD":[1.01,3.35],"DR@XAGUSD":[1.01,3.35],"DR@BTCUSD":[1.01,3.35],"DX@EURUSD":[1.0,3.14],"DX@GBPUSD":[1.0,3.14],"DX@AUDUSD":[1.0,3.14],"DX@EURJPY":[1.0,3.14],"DX@GBPJPY":[1.0,3.14],"DX@AUDJPY":[1.0,3.14],"DX@XAUUSD":[1.0,3.14],"DX@XAGUSD":[1.0,3.14],"DX@BTCUSD":[1.0,3.14],"DX@US30":[1.0,3.14],"DX@US500":[1.0,3.14],"DX@US100":[1.0,3.14],"DX@JP225":[1.0,3.14],"M@US30":[0.077,0.51],"M@US500":[0.132,0.51]};
const EAL_BT_ = {"DX@AUDJPY":[0.0, -1.027, 0.0], "DX@AUDUSD":[40.0, 0.202, 1.33], "DX@BTCUSD":[33.3, 0.335, 1.45], "DX@EURJPY":[11.1, -0.182, 0.72], "DX@EURUSD":[41.2, 1.213, 3.69], "DX@GBPJPY":[53.3, 0.509, 2.52], "DX@GBPUSD":[50.0, 0.888, 2.82], "DX@XAUUSD":[69.2, 2.829, 12.01], "DX@JP225":[25.0, 0.084, 1.12], "DX@XAGUSD":[28.6, 2.679, 4.09], "DX@US100":[30.0, 0.97, 2.5], "DX@US30":[40.0, 0.555, 1.88], "DX@US500":[42.9, 0.895, 2.6], "DR@AUDJPY":[66.7, 6.679, 19.13], "DR@AUDUSD":[46.7, 1.336, 3.61], "DR@BTCUSD":[57.1, 2.884, 7.61], "DR@CADJPY":[50.0, 0.918, 2.78], "DR@CHFJPY":[35.7, 0.365, 1.59], "DR@EURJPY":[33.3, 1.104, 2.74], "DR@EURUSD":[14.3, 0.171, 1.2], "DR@GBPJPY":[33.3, 0.707, 2.03], "DR@GBPUSD":[47.8, 0.913, 2.87], "DR@XAUUSD":[16.7, -0.333, 0.62], "DR@JP225":[18.2, -0.593, 0.32], "DR@XAGUSD":[36.4, 0.176, 1.23], "DR@US100":[62.5, 0.966, 3.5], "DR@US30":[66.7, 1.794, 6.28], "DR@US500":[54.5, 1.9, 5.63], "DR@USDCAD":[60.0, 1.715, 5.14], "DR@USDCHF":[33.3, 0.253, 1.36], "DY@AUDJPY":[34.4, 0.935, 2.44], "DY@AUDUSD":[33.3, 0.352, 1.52], "DY@EURJPY":[28.4, 0.453, 1.68], "DY@EURUSD":[38.6, 0.545, 1.9], "DY@GBPJPY":[40.7, 0.698, 2.2], "DY@GBPUSD":[40.3, 0.635, 2.04], "DY@USDJPY":[30.2, 0.395, 1.57], "DC@AUDJPY":[25.0, -0.473, 0.05], "DC@AUDUSD":[66.7, 0.215, 17.65], "DC@EURJPY":[55.6, 1.152, 4.51], "DC@EURUSD":[85.7, 2.068, 15.04], "DC@GBPJPY":[60.0, 0.673, 16.71], "DC@GBPUSD":[16.7, -0.626, 0.02], "DC@USDJPY":[57.1, 0.419, 3.57], "DA@AUDJPY":[35.7, 1.425, 3.21], "DB@AUDJPY":[40.0, 4.345, 7.89], "DW@AUDJPY":[42.3, 1.187, 3.42], "DA@AUDUSD":[23.1, -0.301, 0.64], "DB@AUDUSD":[57.1, 2.856, 7.2], "DW@AUDUSD":[33.3, 0.193, 1.28], "DA@EURJPY":[28.0, 0.11, 1.15], "DB@EURJPY":[33.3, 1.178, 2.84], "DW@EURJPY":[35.6, 0.528, 1.92], "DA@EURUSD":[28.6, 0.315, 1.51], "DB@EURUSD":[20.0, -0.395, 0.49], "DW@EURUSD":[36.6, 0.462, 1.83], "DA@GBPJPY":[46.2, 0.852, 2.54], "DB@GBPJPY":[31.6, 1.054, 2.54], "DW@GBPJPY":[58.3, 1.123, 4.07], "DA@GBPUSD":[42.9, 0.702, 2.24], "DB@GBPUSD":[37.5, 3.431, 6.77], "DW@GBPUSD":[51.4, 1.411, 3.86], "DA@USDJPY":[17.2, 0.012, 1.01], "DB@USDJPY":[26.7, 0.877, 2.13], "DW@USDJPY":[46.4, 1.08, 3.3],
  
  "Q@AUDJPY":[44.1, 0.683, 2.21], "CA@AUDJPY":[48.5, 0.248, 1.49], "C@EURUSD":[54.8, 0.461, 2.1], "C@USDJPY":[46.4, 0.373, 1.75], "DS@JP225":[39.5, 0.255, 1.83], "DS@US500":[42.1, 0.259, 1.78], "DS@XAUUSD":[49.2, 0.27, 1.58],
  "J2@USDJPY":[41.5, 0.565, 2.01], "M@US30":[71.4, 0.077, 1.41], "M@US500":[76.4, 0.132, 1.85], "Q@XAGUSD":[40.6, 0.512, 1.92], "Q@XAUUSD":[44.6, 0.545, 2.04],
  "S@BTCUSD":[33.2, 0.581, 1.82], "S@XAUUSD":[35.6, 0.498, 1.78], "T2@EURUSD":[42.2, 0.533, 1.91], "T@US30":[40.6, 0.304, 1.49], "P@XAUUSD":[48.4, 0.95, 3.0],
  "P@EURUSD":[51.3, 0.373, 1.81], "P@USDJPY":[42.7, 0.266, 1.5], "P@US500":[49.2, 0.254, 1.53], "P@US100":[50.8, 0.298, 1.64], "DL@EURUSD":[59.1, 0.249, 1.59],
  "DL@USDJPY":[54.3, 0.322, 1.76], "HL@EURUSD":[52.8, 1.32, 4.19], "Q@BTCUSD":[37.7, 0.728, 2.19], "IX@US30":[52.1, 0.143, 1.35], "IX@US500":[56.0, 0.144, 1.43],
  "IX@US100":[59.6, 0.331, 1.97], "IX@JP225":[58.6, 0.311, 1.96]};

/** Once a day (from eaWatchdog): per account and EA, live results next to the backtest + order quality. Kept in EA_Health only (not in the app). */
function ealHealth_() {
  const today = ealNow_().slice(0, 10), sh = ealSheet_('health');
  if (ealRows_('health').some(r => String(r.Date).slice(0, 10) === today)) return;
  const by = {}; ealRows_('trades').filter(t => (t.Status === 'CLOSED' || t.Status === 'OPEN') && !String(t.Excluded || '').trim()).forEach(t => { const k = t.Account + '|' + t.EA; (by[k] = by[k] || []).push(t); });
  const out = Object.keys(by).sort().map(k => {
    const [acc, ea] = k.split('|'), xs = by[k], closed = xs.filter(t => t.Status === 'CLOSED'), R = closed.map(t => Number(t.R) || 0);
    const n = R.length, w = R.filter(r => r > 0).length, pos = R.filter(r => r > 0).reduce((a, b) => a + b, 0), neg = -R.filter(r => r < 0).reduce((a, b) => a + b, 0);
    const avg = n ? R.reduce((a, b) => a + b, 0) / n : '', bt = EAL_BT_[ea] || ['', '', ''];
    const ex = EAL_EXP_[ea], z = (n >= 1 && ex) ? (avg - ex[0]) / (ex[1] / Math.sqrt(n)) : null;   // same ○△× as the app (2026-11-20)
    const judge = z === null ? '少ない' : z >= -1 ? '○ 範囲内' : z >= -2 ? '△ 下振れ' : '× 要確認';
    const sl = xs.map(t => Number(t.Slip)).filter(v => !isNaN(v) && String(v) !== ''), sp = xs.map(t => Number(t.Spread)).filter(v => !isNaN(v));
    const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : '';
    return [today, acc, ea, n, n ? Math.round(w / n * 1000) / 10 : '', avg === '' ? '' : Math.round(avg * 1000) / 1000, neg ? Math.round(pos / neg * 100) / 100 : '',
            Math.round(R.reduce((a, b) => a + b, 0) * 100) / 100, bt[0], bt[1], bt[2], judge, mean(sl), mean(sp)];
  });
  if (out.length) sh.getRange(sh.getLastRow() + 1, 1, out.length, EAL_.health.length).setValues(out);
}

function eaWatchdog() {
  try { ealHealth_(); } catch (e) { ealLog_({level: 'error', message: 'health: ' + e}); }
  const p = PropertiesService.getScriptProperties();
  ['demo', 'live'].forEach(acc => {
    const last = Number(p.getProperty('EA_LAST_HEARTBEAT_' + acc) || 0); if (!last) return;
    const down = Date.now() - last > 2 * 3600e3, flag = 'EA_DOWN_NOTIFIED_' + acc, was = p.getProperty(flag) === '1';
    if (down && !was) { ealTelegram_('EA（' + acc + '）からの通信が 2 時間以上ありません'); p.setProperty(flag, '1'); }
    if (!down && was) { ealTelegram_('EA（' + acc + '）の通信が戻りました'); p.deleteProperty(flag); }
  });
}

/** Daily time trigger, without any Telegram (user 2026-10-25: no stop notices): one row per EA in "EA_Health" each day
 *  (live result vs backtest, average slip / spread). Use this instead of eaWatchdog when the PC-stopped notices are not wanted. */
function eaHealthDaily() {
  try { ealHealth_(); } catch (e) { ealLog_({level: 'error', message: 'health: ' + e}); }
}

function ealTelegram_(text) {
  const p = PropertiesService.getScriptProperties(), tok = p.getProperty('TELEGRAM_BOT_TOKEN'), chat = p.getProperty('TELEGRAM_CHAT_ID');
  if (!tok || !chat) return;
  UrlFetchApp.fetch('https://api.telegram.org/bot' + tok + '/sendMessage', {method: 'post', payload: {chat_id: chat, text: text}, muteHttpExceptions: true});
}
