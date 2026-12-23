# Otter Linux — build scaffold

This directory holds the first, deliberately small build scaffold for Otter
Linux 1.0 “Riverbend”. It is **not** a release pipeline yet. It exists so the
first ISO can be built, booted, and broken in public.

## What works today

- Debian 13 live image configuration with Xfce, the default app set, firmware,
  PipeWire, Flatpak, AppArmor, and the live-boot stack.
- The five Otter tools (`otter`, `den`, `current`, `paw`, and `riffle`), built
  from `packages/otter-tools/` as a `.deb` and installed in the image.
- Riverbend wallpaper, panel layout, fonts, and icons as the Xfce defaults, and
  `paw` opening once at first login.
- Build and QEMU helper scripts, and a GitHub Actions workflow that builds the
  ISO and checks that it boots to the desktop.

## What does not work yet

- Calamares is **not wired**. The packages are commented out in the list; the
  live image boots to a desktop, it does not install yet.
- `grub-btrfs` is not packaged in Debian 13. It has to be vendored from
  upstream before boot-menu snapshot restore works.
- The Riverbend GTK/Qt/Xfwm themes do not exist yet, so `riffle` sets theme
  names that fall back to the default until the theme package lands.
- The ISO is unsigned and there are no mirrors.

## Build without a big machine

`.github/workflows/iso.yml` builds the ISO on GitHub's runners whenever
something under `distro/` is pushed, then boots it with BIOS and UEFI. Each run
keeps the ISO and the boot screenshots for five days. Look under **Artifacts**
on the run's page.

## Requirements

On a Debian 13 machine:

```sh
sudo apt install live-build debootstrap squashfs-tools xorriso \
  isolinux syslinux-common syslinux-efi grub-pc-bin grub-efi-amd64-bin \
  mtools dosfstools qemu-system-x86 \
  build-essential debhelper dh-python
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

Or check that it reaches the desktop, without opening a window:

```sh
sudo apt install librsvg2-bin imagemagick ovmf
./distro/scripts/smoke-test.py distro/build/otter-*.iso          # BIOS
./distro/scripts/smoke-test.py --uefi distro/build/otter-*.iso   # UEFI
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
├── packages/otter-tools/           # The Dam, with debian/ packaging
├── scripts/
│   ├── build-packages.sh           # builds the .deb
│   ├── build-iso.sh
│   ├── smoke-test.py               # headless boot check
│   └── test-qemu.sh
└── build/                          # artefacts (gitignored)
```

## Contributing

Change one thing, build, boot it in QEMU, and write down what broke. The plan
in `../PLAN.md` explains where this is all going.
