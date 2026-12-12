# Otter Linux — build scaffold

This directory holds the first, deliberately small build scaffold for Otter
Linux 1.0 “Riverbend”. It is **not** a release pipeline yet. It exists so the
first ISO can be built, booted, and broken in public.

## What works today

- Debian 13 live image configuration with Xfce, the default app set, firmware,
  PipeWire, Flatpak, AppArmor, and the live-boot stack.
- Prototype versions of the five Otter tools in
  `live-build/config/includes.chroot/usr/local/bin/`: `otter`, `den`,
  `current`, `paw`, and `riffle`.
- A Riverbend wallpaper and a boot-time setup hook.
- Build and QEMU helper scripts.

## What does not work yet

- Calamares is **not wired**. The packages are commented out in the list; the
  live image boots to a desktop, it does not install yet.
- `grub-btrfs` is not packaged in Debian 13. It has to be vendored from
  upstream before boot-menu snapshot restore works.
- The Riverbend GTK/Qt/Xfwm themes do not exist yet, so `riffle` sets theme
  names that fall back to the default until the theme package lands.
- The ISO is unsigned and there are no mirrors.

## Requirements

On a Debian 13 machine:

```sh
sudo apt install live-build debootstrap squashfs-tools xorriso \
  isolinux syslinux-common syslinux-efi grub-pc-bin grub-efi-amd64-bin \
  mtools dosfstools qemu-system-x86
```

## Build

```sh
sudo ./distro/scripts/build-iso.sh
```

The ISO and its SHA-256 file land in `distro/build/`. The build needs root,
network access, and a few gigabytes of free space.

## Test

```sh
sudo ./distro/scripts/test-qemu.sh
```

Or pass a specific ISO:

```sh
sudo ./distro/scripts/test-qemu.sh distro/build/otter-1.0-dev-YYYYMMDD-amd64.iso
```

## First milestone

The first milestone is modest: the live session boots, Xfce starts, the
Riverbend wallpaper appears, and `otter` runs from a terminal. After that:
Calamares, Btrfs subvolumes, Timeshift, and `grub-btrfs`.

## Layout

```
distro/
├── live-build/
│   ├── auto/config                 # lb config options
│   └── config/
│       ├── package-lists/          # otter.list.chroot
│       ├── hooks/live/             # chroot setup
│       └── includes.chroot/        # files copied into the image
├── scripts/
│   ├── build-iso.sh
│   └── test-qemu.sh
└── build/                          # artefacts (gitignored)
```

## Contributing

Change one thing, build, boot it in QEMU, and write down what broke. The plan
in `../PLAN.md` explains where this is all going.
