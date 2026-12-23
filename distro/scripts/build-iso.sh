#!/bin/sh
# Build a development Otter Linux ISO with Debian live-build.
set -eu

HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
LIVE="$HERE/../live-build"
OUT="$HERE/../build"

mkdir -p "$OUT"

if [ "$(id -u)" -ne 0 ]; then
	echo "build-iso.sh: live-build needs root. Re-run with sudo." >&2
	exit 1
fi

if ! command -v lb >/dev/null 2>&1; then
	cat >&2 <<'EOF'
build-iso.sh: live-build is not installed.

On Debian 13:
  sudo apt install live-build debootstrap squashfs-tools xorriso \
    isolinux syslinux-common syslinux-efi grub-pc-bin grub-efi-amd64-bin \
    mtools dosfstools build-essential debhelper dh-python
EOF
	exit 1
fi

echo "==> cleaning previous build"
cd "$LIVE"
lb clean --purge >/dev/null 2>&1 || true

"$HERE/build-packages.sh"

echo "==> building (this takes a while)"
lb build

ISO="$(find . -maxdepth 1 -type f \( -name '*.hybrid.iso' -o -name '*.iso' \) | head -n 1)"
if [ -z "$ISO" ]; then
	echo "build-iso.sh: no ISO was produced." >&2
	exit 1
fi

STAMP="$(date +%Y%m%d)"
NAME="otter-1.0-dev-${STAMP}-amd64.iso"
cp "$ISO" "$OUT/$NAME"
cd "$OUT"
sha256sum "$NAME" > "$NAME.sha256"

cat <<EOF

Built:
  $OUT/$NAME
  $OUT/$NAME.sha256

Boot it:
  sudo $HERE/test-qemu.sh
EOF
