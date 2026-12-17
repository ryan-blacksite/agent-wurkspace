<#
Lets a wurkitoffice:// link open the 3D office on this PC, starting at a named spot.

The chat dashboard's "Enter the 3D office" button (shown when Ryan clicks his own desk) opens
    wurkitoffice://enter?spawn=ceo-desk
This registers that link for the signed-in Windows user only (no admin needed) and points it at
launch_office.ps1, which starts the office with -Spawn=ceo-desk. The WurkitLaunch plugin does the rest.

Packaged build (from GitHub Releases, see docs/BUILDS.md):
    pwsh Scripts/register_launch_link.ps1 -Exe "C:\Builds\wurkspace\<milestone>\WurkitOffice.exe"
No packaged build yet, so open the project in game mode with the editor:
    pwsh Scripts/register_launch_link.ps1 -Editor "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -Project "C:\Projects\wurkit\unreal\WurkitOffice.uproject"
Remove it again:
    pwsh Scripts/register_launch_link.ps1 -Remove
#>
param(
    [string]$Exe,
    [string]$Editor,
    [string]$Project,
    [switch]$Remove
)
$ErrorActionPreference = 'Stop'
$key = 'HKCU:\Software\Classes\wurkitoffice'
$home_ = Join-Path $env:LOCALAPPDATA 'WurkitOffice'

if ($Remove) {
    if (Test-Path $key) { Remove-Item $key -Recurse -Force }
    Write-Host 'wurkitoffice:// links no longer open anything.'
    return
}

if ($Exe) {
    if (-not (Test-Path $Exe)) { throw "Not found: $Exe" }
    $cfg = @{ mode = 'packaged'; exe = (Resolve-Path $Exe).Path }
} elseif ($Editor -and $Project) {
    if (-not (Test-Path $Editor)) { throw "Not found: $Editor" }
    if (-not (Test-Path $Project)) { throw "Not found: $Project" }
    $cfg = @{ mode = 'editor'; exe = (Resolve-Path $Editor).Path; project = (Resolve-Path $Project).Path; map = '/Game/Maps/Floor1' }
} else {
    throw 'Give -Exe for a packaged build, or -Editor and -Project to run it from the editor.'
}

New-Item -ItemType Directory -Force -Path $home_ | Out-Null
$launcher = Join-Path $home_ 'launch_office.ps1'
Copy-Item -Force (Join-Path $PSScriptRoot 'launch_office.ps1') $launcher
$cfg | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $home_ 'launch.json')

New-Item -Force -Path $key | Out-Null
Set-ItemProperty -Path $key -Name '(default)' -Value 'URL:Wurkit Office'
Set-ItemProperty -Path $key -Name 'URL Protocol' -Value ''
New-Item -Force -Path "$key\shell\open\command" | Out-Null
$cmd = "powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$launcher`" `"%1`""
Set-ItemProperty -Path "$key\shell\open\command" -Name '(default)' -Value $cmd

Write-Host "wurkitoffice:// now opens the office ($($cfg.mode)). Test: Start-Process 'wurkitoffice://enter?spawn=ceo-desk'"
