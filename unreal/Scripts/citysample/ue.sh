#!/usr/bin/env bash
# Runs one of these scripts in our project with the real renderer, and a guard that closes that editor if memory runs short.
# Usage: ue.sh <script.py>   (settings go in CITYSAMPLE_* environment variables;
# CITYSAMPLE_ARGS=-RenderOffscreen keeps the view drawing when the PC's screen is locked: use it for pictures and frame rates)
here="$(cd "$(dirname "$0")" && pwd -W)"; proj="${here%/Scripts/citysample}"
export CITYSAMPLE_QUIT=1 CITYSAMPLE_SCRIPTS="$here" PYTHONDONTWRITEBYTECODE=1 MSYS2_ARG_CONV_EXCL='*' MSYS2_ENV_CONV_EXCL='CITYSAMPLE_'
powershell -NoProfile -ExecutionPolicy Bypass -File "$here/guard.ps1" -Script "citysample/$1" &
timeout 2700 "$HOME/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$proj/WurkitOffice.uproject" /Engine/Maps/Entry \
  -EnablePlugins=CitySamplePCG -DisablePlugins=WurkitSwim,WurkitVoyage "-ExecCmds=py $here/$1" \
  "-ini:EditorPerProjectUserSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False" \
  $CITYSAMPLE_ARGS -unattended -nosplash -nosound "-abslog=$proj/Saved/citysample/${1%.py}.log" >/dev/null 2>&1
echo "$1 exit $?"; wait
grep -E "Fatal|Out of video|GPU crash|Device.*Removed|LogPython: Error|LogPCG: Error" "$proj/Saved/citysample/${1%.py}.log" | cut -c1-260 | sort -u -k3 | head -12
