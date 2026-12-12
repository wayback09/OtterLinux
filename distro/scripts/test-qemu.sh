#!/bin/sh
# Boot the most recent Otter ISO in QEMU.
set -eu

HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
OUT="$HERE/../build"

if ! command -v qemu-system-x86_64 >/dev/null 2>&1; then
	echo "test-qemu.sh: qemu is not installed. Try: sudo apt install qemu-system-x86" >&2
	exit 1
fi

if [ "$#" -gt 0 ] && [ -f "$1" ]; then
	ISO="$1"
	shift
else
	ISO="$(find "$OUT" -maxdepth 1 -type f -name 'otter-*.iso' 2>/dev/null | sort | tail -n 1)"
fi

if [ -z "${ISO:-}" ] || [ ! -f "$ISO" ]; then
	echo "test-qemu.sh: no ISO found. Run build-iso.sh first." >&2
	exit 1
fi

KVM=""
if [ -w /dev/kvm ]; then
	KVM="-enable-kvm -cpu host"
else
	echo "test-qemu.sh: /dev/kvm is not writable; QEMU will be slow." >&2
fi

echo "==> booting $ISO"
# shellcheck disable=SC2086
exec qemu-system-x86_64 \
	-m 4096 -smp 2 \
	$KVM \
	-device virtio-vga \
	-cdrom "$ISO" \
	-boot d \
	"$@"
