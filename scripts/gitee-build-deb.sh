#!/usr/bin/env bash
set -euo pipefail

distro="${1:?distro is required}"
arch="${2:?arch is required}"

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  build-essential debhelper fakeroot ocaml

dpkg-buildpackage -us -uc -b

mkdir -p dist
cp ../whereami_*.deb "dist/whereami-${distro}-${arch}.deb"
ls -l "dist/whereami-${distro}-${arch}.deb"
