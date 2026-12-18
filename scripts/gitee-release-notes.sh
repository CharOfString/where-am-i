#!/usr/bin/env bash
set -euo pipefail

if [ -f .git/shallow ]; then
  git fetch --unshallow --tags --force --quiet || true
else
  git fetch --tags --force --quiet || true
fi

tag="$(git describe --tags --exact-match 2>/dev/null || true)"
if [ -z "${tag}" ]; then
  tag="${GITEE_BRANCH:-}"
fi
if [ -z "${tag}" ]; then
  tag="$(git describe --tags --abbrev=0 2>/dev/null || true)"
fi

if [ -n "${tag}" ]; then
  prev="$(git describe --tags --abbrev=0 "${tag}^" 2>/dev/null || true)"
  if [ -n "${prev}" ]; then
    range="${prev}..${tag}"
  else
    range="${tag}"
  fi
  python3 scripts/tag-changelog.py "${range}" > release-notes.md || true
fi

if [ ! -s release-notes.md ]; then
  echo "Release ${tag}" > release-notes.md
fi
cat release-notes.md
