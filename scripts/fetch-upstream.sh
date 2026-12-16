#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
url=https://github.com/reticulatedpines/magiclantern_simplified.git
rev=142472e95054d73640f50789ac0fd66325499d82
if [[ ! -e upstream ]]; then
  git clone --no-checkout "$url" upstream
fi
[[ "$(git -C upstream remote get-url origin)" == "$url" ]]
[[ -z "$(git -C upstream status --porcelain)" ]]
git -C upstream fetch origin "$rev"
git -C upstream checkout --detach "$rev"
[[ "$(git -C upstream rev-parse HEAD)" == "$rev" ]]
