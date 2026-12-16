#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
context=$(mktemp -d)
trap 'rm -rf -- "$context"' EXIT
cp -a docker/. "$context/"
python3 services/render.py "$context/service-dashboards"
cp services/providers.yml "$context/service-providers.yml"
flags=()
[[ ${AGHOST_BUILD_NO_CACHE:-0} == 1 ]] && flags+=(--no-cache)
docker build "${flags[@]}" -t "${SPOOK_IMAGE:-aghost-spook:local}" "$context"
