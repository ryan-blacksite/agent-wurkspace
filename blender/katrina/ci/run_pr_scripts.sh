#!/usr/bin/env bash
# Validate changed Katrina Blender entry-point scripts on a PR.
set -euo pipefail

REPO_ROOT="${GITHUB_WORKSPACE:-$(cd "$(dirname "$0")/../../.." && pwd)}"
KATRINA_DIR="$REPO_ROOT/blender/katrina"
CI_DIR="$KATRINA_DIR/ci"
ARTIFACT_ROOT="${ARTIFACT_ROOT:-$REPO_ROOT/ci-artifacts/blender-katrina}"
SKIP_FILE="$CI_DIR/skip_scripts.txt"
BLENDER_BIN="${BLENDER_BIN:-blender}"

MODEL_PATTERNS='*.glb *.gltf *.obj *.fbx *.stl *.blend *.usd *.usdz'
PREVIEW_PATTERNS='*.png *.jpg *.jpeg *.webp'

should_skip() {
  local rel="$1"
  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%%#*}"
    line="$(echo "$line" | xargs)"
    [[ -z "$line" ]] && continue
    if [[ "$rel" == "$line" ]]; then
      return 0
    fi
  done < "$SKIP_FILE"
  return 1
}

has_glob() {
  local dir="$1"
  shift
  local pat
  for pat in "$@"; do
    compgen -G "$dir/$pat" >/dev/null && return 0
  done
  return 1
}

find_model() {
  local dir="$1"
  local pat
  for pat in $MODEL_PATTERNS; do
    local match
    match=$(compgen -G "$dir/$pat" | head -n 1 || true)
    if [[ -n "$match" ]]; then
      echo "$match"
      return 0
    fi
  done
  return 1
}

if [[ $# -lt 2 ]]; then
  echo "usage: run_pr_scripts.sh <base_sha> <head_sha>" >&2
  exit 2
fi

BASE_SHA="$1"
HEAD_SHA="$2"

mapfile -t CHANGED < <(git -C "$REPO_ROOT" diff --name-only --diff-filter=ACMR "$BASE_SHA" "$HEAD_SHA" -- 'blender/katrina/**/*.py' || true)

if [[ ${#CHANGED[@]} -eq 0 ]]; then
  echo "No changed Python files under blender/katrina/; nothing to validate."
  exit 0
fi

mkdir -p "$ARTIFACT_ROOT"
: > "$ARTIFACT_ROOT/manifest.txt"

FAILED=0

for path in "${CHANGED[@]}"; do
  rel="${path#blender/katrina/}"
  if should_skip "$rel"; then
    echo "SKIP (listed in skip_scripts.txt): $path"
    continue
  fi

  script_path="$REPO_ROOT/$path"
  if [[ ! -f "$script_path" ]]; then
    echo "SKIP (deleted): $path"
    continue
  fi

  slug="$(echo "$rel" | tr '/.' '__')"
  out_dir="$ARTIFACT_ROOT/$slug/output"
  preview_path="$ARTIFACT_ROOT/$slug/preview.png"
  rm -rf "$ARTIFACT_ROOT/$slug"
  mkdir -p "$out_dir"

  echo "=== Running $path ==="
  set +e
  (
    cd "$KATRINA_DIR"
    export OUTPUT_DIR="$out_dir"
    export PREVIEW_PATH="$preview_path"
    "$BLENDER_BIN" -b -P "$script_path"
  ) >"$ARTIFACT_ROOT/$slug/blender.log" 2>&1
  rc=$?
  set -e
  cat "$ARTIFACT_ROOT/$slug/blender.log"

  if [[ $rc -ne 0 ]]; then
    echo "FAIL: $path exited $rc" >&2
    FAILED=1
    continue
  fi

  if ! model_path="$(find_model "$out_dir")"; then
    echo "FAIL: $path exported no model under OUTPUT_DIR=$out_dir" >&2
    FAILED=1
    continue
  fi

  if [[ ! -f "$preview_path" ]] && ! has_glob "$out_dir" $PREVIEW_PATTERNS; then
    echo "No preview from script; rendering fallback preview..."
    set +e
    "$BLENDER_BIN" -b -P "$CI_DIR/render_preview.py" -- "$out_dir" "$preview_path" \
      >>"$ARTIFACT_ROOT/$slug/blender.log" 2>&1
    prev_rc=$?
    set -e
    if [[ $prev_rc -ne 0 ]] || [[ ! -f "$preview_path" ]]; then
      echo "FAIL: could not produce preview for $path" >&2
      FAILED=1
      continue
    fi
  fi

  echo "$path|$model_path|$preview_path" >> "$ARTIFACT_ROOT/manifest.txt"
  echo "OK: $path -> $model_path"
done

if [[ $FAILED -ne 0 ]]; then
  exit 1
fi

echo "All Katrina Blender scripts passed."