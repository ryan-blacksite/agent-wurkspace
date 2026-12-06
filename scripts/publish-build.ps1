<#
Publishes a packaged Unreal build as a GitHub pre-release (split into <=1900 MiB parts).
Usage: pwsh scripts/publish-build.ps1 -Folder C:\Builds\wurkspace\floor1-lit -Milestone floor1-lit
Needs: gh signed in (gh auth status), tar (built into Windows 10+). Free: GitHub Releases, no LFS.
#>
param(
  [Parameter(Mandatory)] [string] $Folder,
  [Parameter(Mandatory)] [string] $Milestone,
  [string] $Repo = "ryan-blacksite/agent-wurkspace",
  [string] $Notes = ""
)
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Folder -PathType Container)) { throw "Folder not found: $Folder" }
if ($Milestone -notmatch '^[A-Za-z0-9._-]+$') { throw "Milestone may only use letters, numbers, . _ -" }
gh auth status | Out-Null
$tag = "build-$(Get-Date -Format yyyyMMdd)-$Milestone"
$sha = (git rev-parse HEAD).Trim()
$stage = Join-Path ([System.IO.Path]::GetTempPath()) "wurkspace-$tag"
New-Item -ItemType Directory -Force -Path $stage | Out-Null
$tar = Join-Path $stage "whole.tar"
tar -cf $tar -C $Folder .
if ($LASTEXITCODE -ne 0) { throw "tar failed" }

$partSize = 1900MB
$prefix = "agent-wurkspace-$tag.tar.part"
$buf = New-Object byte[] (64MB)
$in = [System.IO.File]::OpenRead($tar)
$n = 0
try {
  while ($in.Position -lt $in.Length) {
    $n++
    $out = [System.IO.File]::Create((Join-Path $stage ("{0}{1:D3}" -f $prefix, $n)))
    try {
      $written = 0L
      while ($written -lt $partSize -and $in.Position -lt $in.Length) {
        $want = [Math]::Min($buf.Length, $partSize - $written)
        $read = $in.Read($buf, 0, $want)
        if ($read -le 0) { break }
        $out.Write($buf, 0, $read)
        $written += $read
      }
    } finally { $out.Dispose() }
  }
} finally { $in.Dispose() }
Remove-Item $tar

$parts = Get-ChildItem $stage -Filter "$prefix*" | Sort-Object Name
$sums = $parts | ForEach-Object { "{0}  {1}" -f (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower(), $_.Name }
$sumFile = Join-Path $stage "SHA256SUMS.txt"
$sums | Set-Content -Encoding ascii $sumFile

$body = "Milestone: $Milestone`nCommit: $sha`n`n$Notes`n`nParts: $($parts.Count). Reassemble and verify: see docs/BUILDS.md."
gh release create $tag --repo $Repo --prerelease --target $sha --title "$Milestone ($tag)" --notes $body @($parts.FullName) $sumFile
if ($LASTEXITCODE -ne 0) { throw "gh release create failed" }
Remove-Item -Recurse -Force $stage
Write-Host "Published: https://github.com/$Repo/releases/tag/$tag"
