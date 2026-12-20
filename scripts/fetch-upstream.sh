#!/usr/bin/env bash
# Fetch the pinned upstream revision. Default: full clone with history.
# --shallow: depth-1 fetch of exactly the pinned revision, for fast PR gates.
set -euo pipefail
cd "$(dirname "$0")/.."
url=https://github.com/reticulatedpines/magiclantern_simplified.git
rev=142472e95054d73640f50789ac0fd66325499d82

shallow=0
for arg in "$@"; do
  case "$arg" in
    --shallow) shallow=1 ;;
    *) echo "usage: $0 [--shallow]" >&2; exit 2 ;;
  esac
done

if [[ ! -e upstream ]]; then
  if [[ $shallow == 1 ]]; then
    git init -q upstream
    git -C upstream remote add origin "$url"
    git -C upstream fetch -q --depth 1 origin "$rev"
    git -C upstream checkout -q --detach FETCH_HEAD
  else
    git clone "$url" upstream
  fi
fi

[[ "$(git -C upstream remote get-url origin)" == "$url" ]]
[[ -z "$(git -C upstream status --porcelain)" ]]

if [[ $shallow == 0 ]]; then
  git -C upstream fetch origin "$rev"
  git -C upstream checkout --detach "$rev"
fi

[[ "$(git -C upstream rev-parse HEAD)" == "$rev" ]]
