# Start the new live EA for one account kind (demo | live) and keep it running (2026-10-24).
# This window is the watcher: it restarts the EA if it stops, restarts MT5 if MT5 closes, and keeps the PC awake.
# Closing this window (or STOP_LIVE_EA_*.bat) stops the EA. Open positions keep their stop-loss on the MT5 server.
# 2026-12-27: also keeps the clock EA (mt5_ea.clock.main_clock) running next to it, one per account (docs/CLOCK_EA.md).
param([string]$Kind = "demo")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)        # repository folder (mt5_ea's parent)
$Host.UI.RawUI.WindowTitle = "新EA ($Kind) - このウィンドウを閉じると EA が止まります"
$env:EA_ACCOUNT_KIND = $Kind
if ($Kind -eq "live") { $env:EA_LIVE_LOGIN = $env:EA_REAL_LOGIN; $env:EA_MT5_PATH = $env:EA_REAL_MT5_PATH }
else { $env:EA_LIVE_LOGIN = $env:EA_DEMO_LOGIN; $env:EA_MT5_PATH = $env:EA_DEMO_MT5_PATH }
if (-not $env:EA_GAS_URL -or -not $env:EA_GAS_KEY) { throw "Run CONFIGURE_LIVE_EA.bat first." }

# EA records live OUTSIDE the program folder, so replacing the program never loses them
$data = Join-Path $env:USERPROFILE "TradeEA_data"
New-Item -ItemType Directory -Force -Path $data | Out-Null

# Refuse a second copy for the same account kind (two copies would place every order twice)
$pidFile = Join-Path $data ("live_{0}.pid" -f $Kind)
if (Test-Path $pidFile) {
    $old = Get-CimInstance Win32_Process -Filter ("ProcessId={0}" -f ((Get-Content $pidFile -Raw).Trim())) -ErrorAction SilentlyContinue
    if ($old -and $old.CommandLine -match 'start_live_ea\.ps1') { throw ("The {0} EA is already running (PID {1}). Stop it first." -f $Kind, $old.ProcessId) }
}
Set-Content -Path $pidFile -Value $PID

$env:EA_STATE_FILE = Join-Path $data ("live_state_{0}.json" -f $Kind)
$env:EA_CONFIG_FILE = Join-Path $data ("live_config_{0}.json" -f $Kind)
$env:EA_OUTBOX_DB = Join-Path $data ("live_outbox_{0}.sqlite3" -f $Kind)
$env:EA_LOG_FILE = Join-Path $data ("live_{0}.log" -f $Kind)
$env:PYTHONIOENCODING = "utf-8"
$watchLog = Join-Path $data ("watcher_{0}.log" -f $Kind)

function Say([string]$text, [string]$color = "Gray") {
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $text
    Write-Host $line -ForegroundColor $color
    Add-Content -Path $watchLog -Value $line -Encoding UTF8
}

# The clock EA has files of its own (given to the clock process only, see Start-Program)
$clockEnv = @{
    EA_OUTBOX_DB     = Join-Path $data ("clock_outbox_{0}.sqlite3" -f $Kind)
    CLOCK_STATE_FILE = Join-Path $data ("clock_state_{0}.json" -f $Kind)
    CLOCK_LOG_FILE   = Join-Path $data ("clock_{0}.log" -f $Kind)
}
$clockAlive = Join-Path $data ("clock_state_{0}.alive" -f $Kind)   # touched every second by a healthy clock
$clockOff = Join-Path $data ("clock_off_{0}.txt" -f $Kind)         # while this file exists the clock is not started (lots check not passed)

# Keep old logs small: move a log over 20 MB aside (one old copy is kept)
foreach ($f in @($env:EA_LOG_FILE, $watchLog, $clockEnv.CLOCK_LOG_FILE)) {
    if ((Test-Path $f) -and (Get-Item $f).Length -gt 20MB) { Move-Item $f ($f + ".1") -Force }
}

# Keep the PC from going to sleep while this window is open (the screen may still turn off)
Add-Type -Namespace TradeEA -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][TradeEA.Power]::SetThreadExecutionState([uint32]"0x80000001")   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED

$mt5Exe = if ($env:EA_MT5_PATH) { $env:EA_MT5_PATH } else { "C:\Program Files\XMTrading MT5\terminal64.exe" }
function Mt5Running { [bool](Get-Process terminal64 -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $mt5Exe }) }
function Ensure-Mt5 {
    if (Mt5Running) { return }
    Say "MT5 is not running: starting it" Yellow
    Start-Process explorer.exe -ArgumentList "`"$mt5Exe`""   # started through explorer so STOP never closes MT5
    for ($i = 0; $i -lt 24 -and -not (Mt5Running); $i++) { Start-Sleep 5 }
    Start-Sleep 30                                            # let it log in and load prices
}

# One-time check before starting: right account, connected, Algo Trading on
function Check-Mt5 {
    $code = @"
import os, MetaTrader5 as m
p = os.environ.get('EA_MT5_PATH') or None
if not (m.initialize(p) if p else m.initialize()): print('NG MT5 not reachable:', m.last_error()); raise SystemExit
a, t = m.account_info(), m.terminal_info()
want = os.environ.get('EA_LIVE_LOGIN', '')
print(('OK' if a and str(a.login) == want else 'NG'), 'account', a.login if a else None, 'want', want)
print(('OK' if t.connected else 'NG'), 'connected to the server' if t.connected else 'not connected to the server')
print(('OK' if t.trade_allowed else 'NG'), 'Algo Trading is ON' if t.trade_allowed else 'Algo Trading is OFF: press the Algo Trading button in MT5 or no order can be placed')
"@
    try {
        $ErrorActionPreference = "Continue"
        $out = $code | py - 2>&1
        foreach ($l in $out) { Say ("check: " + $l) ($(if ("$l" -like "OK*") { "Green" } else { "Red" })) }
    } catch { Say ("check failed: " + $_) Red }
}

Say ("Live EA ({0}) account {1}: watcher started" -f $Kind, $env:EA_LIVE_LOGIN) Green
Ensure-Mt5
Check-Mt5

# 2026-11-21: the demo EA also starts the discretionary alerts window (its own window, read only). alerts.py holds a lock file,
# so a second copy (double-click, or the demo EA started again) just says "already running" and closes.
if ($Kind -eq "demo" -and $env:EA_ALERTS_AUTO -ne "0") {
    $alertsBat = Join-Path $PSScriptRoot "ALERTS_START.bat"
    if (Test-Path $alertsBat) { Start-Process cmd.exe -ArgumentList "/c", "`"$alertsBat`"" -WorkingDirectory $PSScriptRoot; Say "discretionary alerts window started (closes by itself if one is already running)" Cyan }
}

# The two programs of this account. Each one is restarted on its own; the other keeps running.
# After a failure the wait is Reset seconds when the program had run for over 10 minutes, otherwise twice the last wait (up to 5 minutes).
# 2026-12-28: the clock must enter within 60 s of its time, so it is looked at every 2 s and waits 5, 10, 20, 40 ... s. The EA keeps 10 s and 30 / 60 ... s.
$programs = @(
    [pscustomobject]@{ Name = "the EA"; Module = "mt5_ea.live.main_live"; Env = @{}; OffFile = $null; AliveFile = $null; Proc = $null; Started = $null; Wait = 30; Reset = 30; Fast = $false; Next = [datetime]::MinValue; Stale = 0; ToldOff = $false }
    [pscustomobject]@{ Name = "the clock"; Module = "mt5_ea.clock.main_clock"; Env = $clockEnv; OffFile = $clockOff; AliveFile = $clockAlive; Proc = $null; Started = $null; Wait = 2.5; Reset = 5; Fast = $true; Next = [datetime]::MinValue; Stale = 0; ToldOff = $false }
)

function Start-Program($p) {
    Say ("starting {0}" -f $p.Name) Cyan
    $saved = @{}
    foreach ($n in @($p.Env.Keys)) { $saved[$n] = [Environment]::GetEnvironmentVariable($n); [Environment]::SetEnvironmentVariable($n, $p.Env[$n]) }
    try {
        $p.Started = Get-Date; $p.Stale = 0
        $p.Proc = Start-Process py -ArgumentList "-m", $p.Module -NoNewWindow -PassThru
        $null = $p.Proc.Handle                                # keep the handle so the exit code can be read later
    } finally {
        foreach ($n in @($saved.Keys)) { [Environment]::SetEnvironmentVariable($n, $saved[$n]) }    # never leaks into the other program
    }
}

function Stop-Program($p) {
    if ($p.Proc -and -not $p.Proc.HasExited) { taskkill /T /F /PID $p.Proc.Id | Out-Null; $p.Proc.WaitForExit(10000) | Out-Null }
    $p.Proc = $null; $p.Next = [datetime]::MinValue
}

# True when the program has run for 10 minutes and its sign of life is over 5 minutes old, seen twice in a row (so waking the PC from sleep does not count)
function Is-Hung($p) {
    if (-not $p.AliveFile -or ((Get-Date) - $p.Started).TotalMinutes -lt 10) { return $false }
    $f = Get-Item $p.AliveFile -ErrorAction SilentlyContinue
    if ($f -and ((Get-Date) - $f.LastWriteTime).TotalMinutes -lt 5) { $p.Stale = 0; return $false }
    $p.Stale++
    return ($p.Stale -ge 2)
}

$tick = 0
while ($true) {
    $full = ($tick % 5 -eq 0); $tick++                        # every 5th pass (10 s) looks at everything; the passes between only at the clock's exit
    if ($full -and -not (Mt5Running)) {
        if ($programs | Where-Object { $_.Proc }) { Say "MT5 closed: restarting MT5 and both programs" Yellow }
        foreach ($p in $programs) { Stop-Program $p }
        Ensure-Mt5
    }
    foreach ($p in $programs) {
        if (-not $full -and -not $p.Fast) { continue }
        if ($p.Proc -and $p.Proc.HasExited) {
            # A run that lasted over 10 minutes resets the wait; quick failures wait longer each time (up to 5 minutes)
            if (((Get-Date) - $p.Started).TotalMinutes -gt 10) { $p.Wait = $p.Reset } else { $p.Wait = [Math]::Min($p.Wait * 2, 300) }
            Say ("{0} stopped (exit {1}): starting again in {2} s" -f $p.Name, $p.Proc.ExitCode, $p.Wait) Yellow
            $p.Proc = $null; $p.Next = (Get-Date).AddSeconds($p.Wait)
        } elseif ($full -and $p.Proc -and (Is-Hung $p)) {
            Say ("{0} shows no sign of life for 5 minutes: restarting it" -f $p.Name) Yellow
            Stop-Program $p
        }
        if (-not $p.Proc -and (Get-Date) -ge $p.Next) {
            if (-not $full -and -not (Mt5Running)) { continue }   # MT5 closed: the next full pass starts it first (Python would start MT5 inside this window)
            if ($p.OffFile -and (Test-Path $p.OffFile)) {
                if (-not $p.ToldOff) { Say ("{0} is not started while {1} exists" -f $p.Name, (Split-Path -Leaf $p.OffFile)) Yellow; $p.ToldOff = $true }
                continue
            }
            $p.ToldOff = $false
            Start-Program $p
        }
    }
    Start-Sleep 2
}
