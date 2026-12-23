#!/bin/sh
# Build the Otter .deb packages and hand them to live-build.
set -eu

HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SRC="$HERE/../packages/otter-tools"
DEST="$HERE/../live-build/config/packages.chroot"

if ! command -v dpkg-buildpackage >/dev/null 2>&1; then
	echo "build-packages.sh: missing tools. Try: sudo apt install build-essential debhelper dh-python" >&2
	exit 1
fi

# Build in a temporary copy so the source tree stays clean.
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cp -R "$SRC" "$WORK/otter-tools"

echo "==> building otter-tools"
(cd "$WORK/otter-tools" && dpkg-buildpackage -b -us -uc)

mkdir -p "$DEST"
rm -f "$DEST"/otter-tools_*.deb
cp "$WORK"/otter-tools_*.deb "$DEST/"
ls -l "$DEST"
