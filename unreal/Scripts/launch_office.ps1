<#
Opens the 3D office from a wurkitoffice:// link. Windows runs this; register_launch_link.ps1 sets it up
and copies it to %LOCALAPPDATA%\WurkitOffice next to launch.json.

Only the spot name is taken from the link, and only letters, digits and dashes, so a link from any page
can't pass anything else to the game. If the office is already open it is brought to the front instead
of opening a second copy (it stays where the visitor is; use the console's Wurkit.GoTo to move).
#>
param([string]$Link = '')
$ErrorActionPreference = 'Stop'
$cfg = Get-Content -Raw (Join-Path $PSScriptRoot 'launch.json') | ConvertFrom-Json

$spot = ''
if ($Link -match '[?&]spawn=([A-Za-z0-9-]{1,40})') { $spot = $Matches[1].ToLower() }

# In editor mode only a -game copy counts as the open office: the editor itself (often open on this PC, with
# WurkitOffice in its title) must not swallow the click.
$running = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
    $_.ExecutablePath -and ($_.ExecutablePath -ieq $cfg.exe) -and
    ($cfg.mode -eq 'packaged' -or ($_.CommandLine -match '\s-game(\s|$)' -and $_.CommandLine -match 'WurkitOffice'))
} | Select-Object -First 1
if ($running) {
    (New-Object -ComObject WScript.Shell).AppActivate([int]$running.ProcessId) | Out-Null
    return
}

$args_ = @()
if ($cfg.mode -eq 'editor') { $args_ += "`"$($cfg.project)`"", $cfg.map, '-game', '-windowed', '-ResX=1920', '-ResY=1080' }
if ($spot) { $args_ += "-Spawn=$spot" }
Start-Process -FilePath $cfg.exe -ArgumentList $args_
