# Closes only the Unreal editor running the given script if the PC runs short of memory.
param([string]$Script, [double]$MinRamGB = 2, [double]$MinCommitGB = 6)
$p = $null
for ($i = 0; $i -lt 60 -and -not $p; $i++) { $p = Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object { $_.CommandLine -like "*$Script*" } | Select-Object -First 1; Start-Sleep 1 }
if (-not $p) { "no editor running $Script appeared"; exit }
$min = 99
while (Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue) {
  $os = Get-CimInstance Win32_OperatingSystem; $r = $os.FreePhysicalMemory / 1MB; $c = $os.FreeVirtualMemory / 1MB
  if ($r -lt $min) { $min = $r }
  if ($r -lt $MinRamGB -or $c -lt $MinCommitGB) { Stop-Process -Id $p.ProcessId -Force; "GUARD stopped the editor: free RAM {0:N1} GB, commit {1:N1} GB" -f $r, $c; exit }
  Start-Sleep 2
}
"editor closed by itself; lowest free RAM {0:N1} GB" -f $min
