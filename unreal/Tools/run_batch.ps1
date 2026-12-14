# Applies a batch of swarm scripts to the Floor 1 level on the PC, end to end, with no one watching.
#   powershell -File unreal/Tools/run_batch.ps1 -ScriptList par_a,par_b,par_c
# Steps (unreal/PIPELINE.md): preflight (nothing uncommitted, guard passes) -> run each script under the apply
# gate (batch_runner.py; a failed script is thrown away by restarting the editor from disk) -> level guard ->
# screenshot compare against the last good set -> commit to bridget/pc-batch-<stamp>, push, open the PR.
# It stops before committing if the guard fails, and never resets or pulls the level.
param([Parameter(Mandatory = $true)][string]$ScriptList, [switch]$Resume)
$Scripts = @($ScriptList -split "[,\s]+" | Where-Object { $_ })
$ErrorActionPreference = "Stop"
$Repo = "C:/Projects/wurkit/bridget/agent-wurkspace"
$Runner = $env:WURKIT_RUNNER_DIR; if (-not $Runner) { $Runner = "C:/Projects/wurkit/_runner" }
$Editor = "C:\Users\Blacksite Labs\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$Stamp = Get-Date -Format "yyyyMMdd-HHmm"
$env:WURKIT_RUNNER_DIR = $Runner; $env:WURKIT_BATCH = $Stamp
$Log = "$Runner/batch_progress.log"
function Say($m) { Add-Content -Encoding utf8 "$Runner/run_batch.log" "$(Get-Date -Format HH:mm:ss) $m"; Write-Output $m }
Set-Location $Repo

# 1. Preflight: the level on disk must be fully committed, and must pass the guard, before anything runs.
# -Resume carries on a batch the editor died in: its saved work stays, and it starts at next_index.txt.
$dirty = git status --porcelain --untracked-files=no -- unreal/Content
if ($dirty -and -not $Resume) { Say "STOP: uncommitted level changes. Commit and push them first:"; $dirty | Select-Object -First 20; exit 1 }
if (-not $Resume) {
  python unreal/Tools/level_guard.py; if ($LASTEXITCODE) { Say "STOP: level guard fails before the batch"; exit 1 }
  git ls-files --others --exclude-standard -- unreal/Content | Set-Content -Encoding utf8 "$Runner/untracked_before.txt"
}
$untrackedBefore = @(Get-Content "$Runner/untracked_before.txt" -ErrorAction SilentlyContinue)
Get-Process UnrealEditor -ErrorAction SilentlyContinue | Stop-Process -Force
Set-Content -Encoding ascii "$Runner/order.txt" ($Scripts -join "`n")
if (-not $Resume) {
  Set-Content -Encoding ascii "$Runner/next_index.txt" "0"
  Remove-Item "$Runner/owned_prefixes.txt" -ErrorAction SilentlyContinue
}
Remove-Item "$Runner/restart.flag" -ErrorAction SilentlyContinue
$crashAt = -1; $crashes = 0
Say "batch ${Stamp}: $($Scripts.Count) scripts"

# 2. Apply under the gate. A failed script leaves restart.flag; restarting from disk throws its changes away.
while ($true) {
  $start = (Get-Content $Log -ErrorAction SilentlyContinue).Count
  # A killed editor leaves autosaves, and the Restore Packages box then blocks the next launch.
  Remove-Item -Recurse -Force "$Repo/unreal/Saved/Autosaves" -ErrorAction SilentlyContinue
  if (Test-Path $Log) { (Get-Item $Log).LastWriteTime = Get-Date }
  Start-Process $Editor -ArgumentList "`"$Repo/unreal/WurkitOffice.uproject`"", "-ExecCmds=`"py $Repo/unreal/Tools/batch_runner.py`""
  $t0 = Get-Date
  while ($true) {
    Start-Sleep 15
    if (Test-Path "$Runner/restart.flag") { Say "gate failed: $(Get-Content $Runner/restart.flag); restarting from disk"; break }
    $new = Get-Content $Log | Select-Object -Skip $start
    if ($new -match " DONE$") { break }
    # Editor gone, or no runner progress for 30 minutes: restart it. The same script dying twice is skipped.
    $idle = ((Get-Date) - (Get-Item $Log).LastWriteTime).TotalMinutes
    if (-not (Get-Process UnrealEditor -ErrorAction SilentlyContinue) -or $idle -gt 30) {
      $at = [int](Get-Content "$Runner/next_index.txt")
      if ($at -eq $crashAt) { $crashes++ } else { $crashAt = $at; $crashes = 1 }
      Say "editor died or hung at script $($at + 1) ($($Scripts[$at])); restart $crashes"
      if ($crashes -ge 2) {
        Add-Content "$Runner/apply_failures.tsv" "$(Get-Date -Format 'yyyy-MM-dd HH:mm')`t$($Scripts[$at])`teditor crashed or hung twice"
        Set-Content -Encoding ascii "$Runner/next_index.txt" "$($at + 1)"
      }
      Set-Content "$Runner/restart.flag" "crash"
      break
    }
    if (((Get-Date) - $t0).TotalHours -gt 6) { Say "STOP: batch ran over 6 hours"; Get-Process UnrealEditor | Stop-Process -Force; exit 1 }
  }
  Start-Sleep 5
  Get-Process UnrealEditor -ErrorAction SilentlyContinue | Stop-Process -Force
  Start-Sleep 5
  if (Test-Path "$Runner/restart.flag") { Remove-Item "$Runner/restart.flag"; continue }
  break
}

# 3. Level guard. The prefixes the batch's own scripts rebuilt may change count; nothing else may.
$own = (Get-Content "$Runner/owned_prefixes.txt" -ErrorAction SilentlyContinue | Where-Object { $_ } | Sort-Object -Unique) -join ","
python unreal/Tools/level_guard.py "--allow=$own"
if ($LASTEXITCODE) { Say "STOP: level guard failed after the batch. Not committed; the level on disk needs a look."; exit 1 }

# 4. Screenshots against the last good set.
# Off by default (Ryan, Dec 14: speed first). Set WURKIT_SHOTS=1 to take and compare the fixed shots.
$shotsFlag = 0
if ($env:WURKIT_SHOTS -eq "1") {
  python unreal/Tools/compare_shots.py "$Runner/shots/$Stamp" "$Runner/shots/good" | Tee-Object -FilePath "$Runner/shots/$Stamp/compare.txt"
  $shotsFlag = $LASTEXITCODE
}

# 5. Commit what the batch made (never files that were untracked before it), push, open the PR.
python unreal/Tools/level_guard.py "--allow=$own" --update | Out-Null
$branch = "bridget/pc-batch-$Stamp"
git checkout -b $branch
git add -u -- unreal/Content unreal/Tools/level_baseline.tsv
$untrackedAfter = git ls-files --others --exclude-standard -- unreal/Content
$newFiles = $untrackedAfter | Where-Object { $untrackedBefore -notcontains $_ }
if ($newFiles) { $newFiles | ForEach-Object { git add -- $_ } }
$fails = Get-Content "$Runner/apply_failures.tsv" -ErrorAction SilentlyContinue | Where-Object { $_ -like "$((Get-Date).ToString('yyyy-MM-dd'))*" }
$msg = "PC batch ${Stamp}: $($Scripts -join ', ')`n`nApplied under the gate; level guard passed.`nScreenshot compare: $(if ($shotsFlag) { 'BIG CHANGES, see compare.txt' } else { 'no big changes' }).`nGate failures (not applied): $(if ($fails) { $fails -join '; ' } else { 'none' })`n`nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git commit -q -m $msg
git push -u origin $branch
gh pr create --base main --head $branch --title "PC batch ${Stamp}: $($Scripts.Count) scripts" --body "$msg`n`n🤖 Generated with [Claude Code](https://claude.com/claude-code)"
if ($env:WURKIT_SHOTS -eq "1" -and -not $shotsFlag) {
  Remove-Item -Recurse -Force "$Runner/shots/good" -ErrorAction SilentlyContinue
  Copy-Item -Recurse "$Runner/shots/$Stamp" "$Runner/shots/good"
}
Say "batch $Stamp done: branch $branch"
