#!/usr/bin/env bash
set -euo pipefail

distro="${1:?distro is required}"
arch="${2:?arch is required}"

if [ ! -f /etc/pacman.d/gnupg/trustdb.gpg ]; then
  pacman-key --init
  if [ -f /usr/share/pacman/keyrings/archlinuxarm.gpg ]; then
    pacman-key --populate archlinux archlinuxarm
  else
    pacman-key --populate archlinux
  fi
fi

pacman --disable-sandbox -Syu --noconfirm --needed ocaml shadow zstd

if grep -q '^PKGEXT=' /etc/makepkg.conf; then
  sed -i "s|^PKGEXT=.*|PKGEXT='.pkg.tar.zst'|" /etc/makepkg.conf
else
  echo "PKGEXT='.pkg.tar.zst'" >> /etc/makepkg.conf
fi

if ! id builder >/dev/null 2>&1; then
  useradd -m builder
fi

rm -rf /tmp/whereami-build
mkdir -p /tmp/whereami-build/arch
cp Makefile COPYING README.md /tmp/whereami-build/
cp -a src /tmp/whereami-build/src
cp arch/PKGBUILD /tmp/whereami-build/arch/PKGBUILD
chown -R builder:builder /tmp/whereami-build

runuser -u builder -- bash -c 'cd /tmp/whereami-build/arch && makepkg --noconfirm --cleanbuild'

mkdir -p dist
cp /tmp/whereami-build/arch/whereami-[0-9]*.pkg.tar.zst \
  "dist/whereami-${distro}-${arch}.pkg.tar.zst"
ls -l "dist/whereami-${distro}-${arch}.pkg.tar.zst"
