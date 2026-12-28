#!/bin/sh
# Build the Otter .deb packages and hand them to live-build.
set -eu

HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SRC="$HERE/../packages"
DEST="$HERE/../live-build/config/packages.chroot"

if ! command -v dpkg-buildpackage >/dev/null 2>&1; then
	echo "build-packages.sh: missing tools. Try: sudo apt install build-essential debhelper dh-python" >&2
	exit 1
fi

# Build in a temporary copy so the source tree stays clean.
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$DEST"

for NAME in otter-tools calamares-settings-otter; do
	echo "==> building $NAME"
	cp -R "$SRC/$NAME" "$WORK/$NAME"
	(cd "$WORK/$NAME" && dpkg-buildpackage -b -us -uc)
	rm -f "$DEST/$NAME"_*.deb
	cp "$WORK/$NAME"_*.deb "$DEST/"
done
ls -l "$DEST"
