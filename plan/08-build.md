# 08 · Build machine and pipeline

## The short version

You need a Debian 13 machine with at least **8 cores, 32 GB RAM, and 1 TB
NVMe**, wired network, and a 16 GB USB stick. More cores and RAM make builds
faster, but they do not change what is possible.

A **12–16 core, 64 GB RAM, 2 TB NVMe** machine is the comfortable target. A
used workstation is the best value. A cloud server is a valid fallback.

The current machine is for planning only. Do not attempt a full ISO build on
it.

## Build machine specification

### Minimum

| Part | Specification | Why |
|------|---------------|-----|
| CPU | 8 cores / 16 threads, x86_64 | debootstrap, package install, squashfs, QEMU |
| RAM | 32 GB | chroot + QEMU + browser + editor without swapping |
| Disk | 1 TB NVMe | 10–15 GB per build, plus VMs, snapshots, ISOs |
| Network | Wired Ethernet | Large downloads; Wi-Fi is slower and less reliable |
| OS | Debian 13 minimal | Matches the build target |
| USB | 16 GB USB 3 | Write test ISOs |
| GPU | Integrated | No GPU compute needed |
| UPS | Optional but recommended | Do not corrupt a build on a power cut |

### Recommended

| Part | Specification | Why |
|------|---------------|-----|
| CPU | 12–16 cores / 24–32 threads (Ryzen 9, Core i7/i9, Xeon W) | 2–3× faster builds |
| RAM | 64 GB | Two VMs, a browser, and a build at once |
| Disk | 2 TB NVMe (or 1 TB NVMe + 2 TB SSD) | Keep several builds and VM images |
| Network | 2.5 GbE or better | Mirror syncs and ISO uploads |
| Monitor | 1440p | Side-by-side logs and docs |
| UPS | 650 VA+ | Protect the build and repo |

### Build time estimates

These are rough, for a full ISO from a clean chroot:

| Machine | Time |
|---------|------|
| 4 cores / 8 GB | 60–120 min, may fail under memory pressure |
| 8 cores / 16 GB | 40–60 min |
| 8 cores / 32 GB | 30–45 min |
| 12 cores / 32 GB | 25–35 min |
| 16 cores / 64 GB | 15–25 min |
| Incremental rebuild after a package change | 5–15 min |
| QEMU smoke test | 5–10 min |
| QEMU install test | 10–20 min |

The long pole is not the CPU. It is downloading packages, running hooks,
compressing squashfs, and testing the result.

### Disk budget

| Item | Size |
|------|------|
| live-build chroot + binary | 10–15 GB per build |
| QEMU disk images | 20–60 GB |
| ISO archive (5 builds) | 15 GB |
| Debian package cache | 5–10 GB |
| VM snapshots | 50–100 GB |
| Working headroom | 200 GB |

1 TB is enough. 2 TB is comfortable. Keep at least 25% free.

### Buying guidance

**Best value: used workstation**

- Dell Precision 5820/7820, HP Z4/Z6 G4, Lenovo P520/P720.
- 8–16 cores, 32–64 GB RAM, NVMe boot, room for a second drive.
- Often cheaper than a new desktop with the same core count.
- Check for proprietary PSU/motherboard parts and noise.

**New desktop**

- AMD Ryzen 7 7700/9700X or Ryzen 9 7900/9900X.
- Intel Core i7-14700 or i9-14900 (watch power/heat).
- 64 GB DDR5, 2 TB NVMe, integrated graphics.
- A quiet case and a quality PSU matter more than RGB.

**Laptop**

An 8-core/32 GB/1 TB laptop can build, but thermals slow it down and a failed
build is harder to recover. Use it as a second machine, not the primary
builder.

**Cloud fallback**

A dedicated server such as Hetzner AX41/AX52 (Ryzen, 64 GB, dual NVMe) costs
roughly €40–60/month. Build over SSH, download the ISO, test locally. This is
a good bridge if the new machine is delayed. Do not put signing keys on a
rented server.

### Test lab

The build machine is not the test fleet. Plan for:

- 3–5 used laptops (ThinkPad T/X/L, Dell Latitude, HP EliteBook).
- One BIOS-only machine.
- One NVIDIA machine.
- One Windows 11 dual-boot machine.
- 2–4 USB sticks (16 GB), labelled.
- A KVM switch or a spare monitor/keyboard.
- A notebook for QA results.

## Build environment

### Operating system

Debian 13 minimal, encrypted disk, SSH key-only access if remote. Do not
install a desktop unless you want one; a lightweight Xfce is fine.

### Packages

```sh
sudo apt install \
  build-essential git curl wget ca-certificates gnupg \
  live-build debootstrap squashfs-tools xorriso \
  isolinux syslinux-common syslinux-efi \
  grub-pc-bin grub-efi-amd64-bin mtools dosfstools \
  qemu-system-x86 qemu-utils virt-manager \
  reprepro dpkg-dev debhelper sbuild \
  minisign mktorrent shellcheck \
  python3 python3-venv \
  rsync openssh-client
```

Optional: `podman` (containerized builds), `diffoscope` (reproducibility),
`expect` (scripted QEMU tests), `shellcheck`.

### Users and directories

```
/var/lib/otter-build/       # chroots, caches, VMs
/srv/otter-repo/            # apt repository staging
/srv/otter-iso/             # release artefacts
/home/builder/otter/        # git checkout
```

Use a dedicated `builder` user with sudo. Do not build as your daily desktop
user if you can avoid it.

### First setup

```sh
sudo apt update
sudo apt install ...            # list above
git clone https://github.com/otterlinux/otter.git
cd otter
make deps
make config
```

The exact first-ISO steps are in [`16-runbook.md`](16-runbook.md).

## Repository layout

```
otter/
├── PLAN.md
├── plan/                     # this library
├── site/                     # built website
├── src/                      # website source
├── tools/                    # site build
├── distro/
│   ├── Makefile
│   ├── live-build/
│   │   ├── auto/
│   │   │   ├── config
│   │   │   ├── build
│   │   │   └── clean
│   │   └── config/
│   │       ├── package-lists/
│   │       ├── hooks/live/
│   │       ├── includes.chroot/
│   │       ├── includes.binary/
│   │       ├── bootloaders/
│   │       └── archives/
│   ├── packages/             # otter-tools, branding, meta, keyring
│   ├── scripts/
│   │   ├── build-iso.sh
│   │   ├── test-qemu.sh
│   │   ├── make-repo.sh
│   │   ├── sign-release.sh
│   │   └── verify-release.sh
│   └── build/                # gitignored
├── tests/
│   ├── qemu/
│   ├── packages/
│   └── lint/
└── docs/
```

## live-build configuration

Start from the scaffold in `distro/live-build/`. Required options:

```sh
lb config noauto \
  --mode debian \
  --distribution trixie \
  --architectures amd64 \
  --linux-flavours amd64 \
  --binary-images iso-hybrid \
  --debian-installer none \
  --archive-areas "main contrib non-free non-free-firmware" \
  --bootappend-live "boot=live components quiet splash username=live hostname=otter" \
  --iso-application "Otter Linux 1.0" \
  --iso-publisher "Otter Linux" \
  --iso-volume "OTTER_1_0_AMD64" \
  --security true \
  --updates true \
  --backports false \
  --source false \
  --memtest none \
  "$@"
```

Notes:

- `--debian-installer none`: Calamares is the installer, not d-i.
- `--linux-flavours amd64`: Debian’s kernel flavour.
- `--iso-volume`: ≤ 32 characters, uppercase, no spaces.
- `--security true` and `--updates true`: include stable security and point
  releases.
- `--backports false`: no surprise kernel jumps.
- `--memtest none`: saves ~100 MB; users can run memtest from another tool.
- `--apt-recommends true` for 0.1; switch to `false` only after the package
  list is audited and missing recommends are added explicitly. Do not flip
  this blindly; it is how desktops lose firmware and fonts.

### Compression

- Development builds: `--compression-options 'zstd -19'` or default zstd for
  speed.
- Release builds: xz (`-e -9`) for size, accepting a slower build.
- Target ISO ≤ 2.8 GB. Measure after each milestone.
- Never ship an ISO whose size grew without an explanation in the changelog.

### Package lists

Keep lists split by purpose:

```
config/package-lists/
├── 00-base.list.chroot
├── 10-firmware.list.chroot
├── 20-desktop.list.chroot
├── 30-apps.list.chroot
├── 40-tools.list.chroot
├── 50-installer.list.chroot
└── 90-remove.list.chroot
```

`90-remove.list.chroot` removes live-only packages from the target where
possible. Calamares handles the rest post-install.

### Hooks

| Hook | Purpose |
|------|---------|
| `0100-otter-setup.hook.chroot` | Services, permissions, build marker |
| `0200-otter-branding.hook.chroot` | Themes, wallpapers, skel, LightDM, GRUB |
| `0300-otter-tools.hook.chroot` | Install Python tools, man pages, completions |
| `0400-otter-cleanup.hook.chroot` | apt clean, logs, machine-id, random seed, history |
| `0500-otter-verify.hook.chroot` | Fail the build if required files/services are missing |

Hooks are shell scripts. They must be idempotent and fail loudly. Do not hide
errors with `|| true` unless the failure is genuinely optional.

### Files in the image

```
includes.chroot/
├── etc/
│   ├── calamares/
│   ├── lightdm/
│   ├── otter/
│   ├── skel/
│   ├── xdg/
│   ├── os-release
│   ├── issue
│   └── default/
├── usr/
│   ├── bin/ or local/bin/
│   ├── lib/otter/
│   ├── share/
│   │   ├── backgrounds/otter/
│   │   ├── themes/
│   │   ├── icons/
│   │   ├── fonts/
│   │   ├── man/
│   │   └── otter/
│   └── local/
└── var/
    └── lib/otter/
```

### Branding in the image

- `/etc/os-release` with `ID=otter`, `ID_LIKE=debian`, `VERSION_ID="1.0"`.
- `/etc/issue` with a small otter and the version.
- LightDM greeter background and theme.
- GRUB theme and timeout.
- Plymouth theme.
- Calamares branding.
- Wallpapers in `/usr/share/backgrounds/otter/`.
- Icons, GTK, xfwm4, Qt configs.
- `/etc/skel` for new users.
- First-run autostart for `paw`.

### Cleanup

Before the squashfs is built:

- `apt clean`
- remove `/var/lib/apt/lists/*`
- remove logs, shell history, `/etc/machine-id`, `/var/lib/dbus/machine-id`
- remove SSH host keys
- remove random seed
- remove the live user’s home contents unless needed for skel
- remove build scripts and temporary files
- keep `/usr/share/doc` for licences; do not strip copyright files

## Build commands

`distro/Makefile` targets:

```
make deps        # install build dependencies
make config      # lb config via auto/config
make build       # clean + build the ISO
make qemu        # boot the newest ISO
make test        # lint + QEMU smoke test
make packages    # build otter-tools, branding, meta, keyring
make repo        # regenerate the apt repository
make sign        # checksums + signatures
make clean       # remove build artefacts
```

Direct script equivalents:

```sh
sudo ./distro/scripts/build-iso.sh
sudo ./distro/scripts/test-qemu.sh
./distro/scripts/make-repo.sh
./distro/scripts/sign-release.sh distro/build/otter-1.0-...iso
```

### Containerized build

Preferred for reproducibility:

```sh
podman run --rm -it --privileged \
  -v "$PWD:/build" -w /build \
  debian:13 \
  bash -c 'apt update && apt install -y live-build ... && ./distro/scripts/build-iso.sh'
```

Use a digest-pinned image for releases. A privileged container is required for
mounting the chroot; a disposable VM is safer. Do not run release builds in a
container you do not control.

### Build logs

- Save `lb build` output to `distro/build/build-YYYYMMDD-HHMM.log`.
- Record the git commit, live-build version, Debian mirror, and host kernel.
- On failure, keep the chroot for inspection; on success, clean it.

## Reproducibility

A release build must be explainable, even if not byte-identical.

- Pin the Debian mirror to `snapshot.debian.org` for release builds.
- Set `SOURCE_DATE_EPOCH` from the git commit date.
- Record:
  - git commit
  - live-build version
  - debootstrap version
  - full `dpkg -l` output
  - apt policy for every repository
  - package checksums
  - kernel version
  - build start/end time
  - host and container versions
- Build twice (different days, same inputs) and compare:
  - package manifests (must match)
  - file lists (must match)
  - ISO contents with `diffoscope` (differences explained)
- Byte-identical ISOs are a stretch goal, not a 1.0 requirement.

## Artefacts

```
otter-1.0-riverbend-amd64.iso
otter-1.0-riverbend-amd64.iso.sha256
otter-1.0-riverbend-amd64.iso.sha512
otter-1.0-riverbend-amd64.iso.minisig
otter-1.0-riverbend-amd64.iso.torrent
otter-1.0-riverbend-amd64.manifest.txt
otter-1.0-riverbend-amd64.packages.txt
otter-1.0-riverbend-amd64.sbom.spdx.json    # optional
```

The manifest includes the build date, git commit, kernel, live-build version,
and a note that the ISO is unsigned if it is a development build.

## Signing

### Keys

| Key | Purpose | Storage |
|-----|---------|---------|
| APT repository key (GPG) | Sign `Release`/`InRelease` | Offline, passphrase, hardware token if possible |
| ISO key (minisign) | Sign checksums | Offline |
| Security contact key (GPG) | Disclosure | Public |

Rules:

- Private keys never enter the repository, CI, or a cloud server.
- Sign on an offline machine or a hardware token.
- Publish the public keys with fingerprints on the website and in the repo.
- Rotate on a published schedule or immediately on suspicion.
- Keep an offline backup of the keys and the revocation certificate.
- Use a dedicated signing user on the build machine; do not sign as root.

### Release signing

```sh
cd distro/build
sha256sum otter-1.0-riverbend-amd64.iso > otter-1.0-riverbend-amd64.iso.sha256
sha512sum otter-1.0-riverbend-amd64.iso > otter-1.0-riverbend-amd64.iso.sha512
minisign -Sm otter-1.0-riverbend-amd64.iso.sha256
mktorrent -a https://iso.otterlinux.org/ -o otter-1.0-riverbend-amd64.iso.torrent \
  otter-1.0-riverbend-amd64.iso
```

Publish verification instructions with the exact commands. Test them on a
clean machine.

## APT repository

- Tooling: `reprepro` (simple, static, well understood).
- Suites: `riverbend`, `riverbend-preview`, `riverbend-edge`.
- Components: `main`.
- Architectures: `amd64` (arm64 later).
- Packages: `otter-tools`, `otter-branding`, `otter-meta`, `otter-keyring`,
  `otter-wallpapers`, `otter-installer`, `grub-btrfs`.
- Build packages with `dpkg-buildpackage -us -uc -b` in a clean chroot.
- Sign `Release` with the repository key; publish `InRelease`.
- Keep old package versions for downgrade and reproducibility; prune only
  with a written policy.
- Serve over HTTPS from `repo.otterlinux.org`; rsync to mirrors.

### Package build rules

- No binaries without source.
- `debian/copyright` and `debian/changelog` complete.
- Lintian clean or every warning explained.
- Reproducible build flags where possible.
- Test install/remove/upgrade in a VM before uploading.

## Mirrors and distribution

- Origin: `iso.otterlinux.org` (static files, HTTPS, no tracking).
- At least two mirrors before 1.0; one can be the origin plus a volunteer.
- rsync push, checksum verification on the mirror, then publish.
- Torrent with the origin as webseed.
- Download page reads a signed JSON metadata file; no hand-edited sizes.
- Keep old releases for at least one year; keep checksums forever.
- If a release is yanked, keep the files but mark them clearly and publish an
  advisory.

## CI

### Pull requests

- Shell syntax (`sh -n`, `shellcheck`).
- Python compile and unit tests.
- Website build and link check.
- Package lint.
- No ISO build on every PR (too slow).

### Scheduled

- Weekly development ISO from `main` in a Debian 13 container.
- QEMU smoke test: boots, reaches LightDM, `otter` runs, services healthy.
- Artifact retained for 14 days.
- Failure notifies the maintainer once.

### Releases

- Manual workflow with a protected environment.
- Build on the maintainer machine or a dedicated runner.
- Sign offline.
- Upload artefacts, update metadata, publish release notes.
- No automatic release from a tag without human review.

### Secrets

- No signing keys in CI.
- No repository push credentials in PR builds.
- Use short-lived tokens for artifact upload only.

## Build failure playbook

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `debootstrap` fails | DNS, mirror, disk | Check network, mirror, free space |
| Package not found | Wrong suite/area | Check `--archive-areas`, package name |
| Hook fails | Missing file, wrong path | Read hook log; run it manually in the chroot |
| Squashfs fails | Disk or RAM | Free space; reduce compression; add RAM |
| ISO too large | Recommends, apps, themes | Audit package list; remove recommends |
| GRUB/EFI boot fails | Missing EFI packages or config | Check `grub-efi-amd64-bin`, ESP layout |
| Calamares missing module | Package/config mismatch | Check `settings.conf`, module paths |
| QEMU won’t boot | KVM, firmware, ISO | Try `-machine q35`, `-bios`, no KVM |
| Build works, install fails | Calamares/Btrfs/subvolumes | Reproduce in QEMU; inspect logs |

## Security of the build machine

- Full-disk encryption.
- No untrusted browser profile on the signing account.
- Build in a VM or container; keep the host minimal.
- Verify downloaded packages; use HTTPS mirrors.
- Keep the signing key offline.
- Back up the repository and build scripts.
- Snapshot the build VM before a release cycle.
- Rebuild the build VM from a script each cycle if practical.

## Acceptance criteria

- A clean Debian 13 install can follow `16-runbook.md` and produce a bootable
  ISO.
- A second build produces the same package manifest.
- The ISO boots in QEMU on BIOS and UEFI.
- The ISO size is within budget and the manifest explains it.
- Artefacts are checksummed and signed.
- The repository is signed and `apt update` works on the installed system.
- The build log and manifest are archived with the release.
- No private key is ever in the repository or CI logs.
