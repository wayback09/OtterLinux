# 00 · Overview

> A small, calm Linux that grows on you.

Otter Linux is a desktop distribution built on Debian 13 “Trixie” stable. It
pairs a lean Xfce 4.20 desktop with warm cream-and-teal branding, safe updates
with Btrfs snapshots, and five small tools called **The Dam**. It is for people
who want a computer that feels finished: quiet, repairable, and theirs.

It is **pre-alpha**. There is no public ISO. The plan, brand, website, build
scaffold, and tool prototypes are public so the work can be reviewed before it
is shipped.

## The one-page plan

| Question | Answer |
|----------|--------|
| Base | Debian 13 “Trixie” stable, x86_64 |
| Kernel | Debian 6.12 LTS, security-patched |
| Desktop | Xfce 4.20 on X11 in 1.0; Labwc/Wayland in 1.1 |
| Installer | Calamares 3.3.x |
| Filesystem | Btrfs with subvolumes and snapshots; ext4 fallback |
| Snapshots | Timeshift + `grub-btrfs` boot entries |
| Updates | Security automatic; feature updates through `current` |
| Apps | Firefox ESR, Thunderbird, LibreOffice, Celluloid, Rhythmbox, GIMP, Evince, Mousepad, File Roller |
| Tools | `paw`, `den`, `current`, `otter`, `riffle` |
| Minimum RAM | 2 GB (4 GB recommended) |
| Minimum disk | 15 GB (25 GB recommended) |
| ISO target | ≤ 2.8 GB |
| Idle memory target | ≤ 650 MB on a clean boot |
| Secure Boot | Off in 1.0; signed path planned for 1.1 |
| Architecture | x86_64 in 1.0; arm64 in 1.1 |
| Editions | Otter (1.0); Drift and Core (1.1) |
| Support | 3 years of security updates per stable release |
| 1.0 release | October 2027 |
| Licence | GPL-3.0-or-later (code), MIT (site), CC BY-SA 4.0 (art/docs) |

## What 1.0 must do

A person can download one ISO, write it to a USB stick, boot it on a normal
laptop, install it without editing a config file, and land on a calm Xfce
desktop with working Wi-Fi, audio, suspend, printing, and a browser.

Then:

- Security updates arrive without drama.
- A full update takes a snapshot first.
- A bad update can be undone from the boot menu in minutes.
- The five tools explain themselves and use standard Debian mechanisms.
- Nothing sends telemetry, asks for an account, or shows an ad.
- The installed system can be upgraded in place to 1.1.

## What 1.0 is not

- Not a gaming distro. It will run Steam, but it will not chase day-one GPU
  support.
- Not an immutable system. Btrfs snapshots are the safety net, not an atomic
  image.
- Not a server. Otter Core is a future netinstall, not a server product.
- Not a Windows clone. The layout will be familiar where it helps and
  different where it matters.
- Not a second Arch. The base is stable Debian on purpose.
- Not a vehicle for AI features, cloud accounts, or subscription prompts.

## Milestones

| When | Milestone | The point |
|------|-----------|-----------|
| Dec 2026 | Phase 0 · Source | Plan, brand, site, scaffold, planning library |
| Jan 2027 | Phase 0b · Workshop | Build machine, git, CI, signing keys, test fleet plan |
| Feb 2027 | 0.1 · Pebble | Bootable live ISO with Xfce and Riverbend branding |
| Apr 2027 | 0.5 · Brook | Calamares, Btrfs install, snapshots, The Dam v1 |
| Jul 2027 | 0.9 · Rapids | Public beta, docs, translations, QA matrix |
| Oct 2027 | 1.0 · Riverbend | Stable, signed, mirrored, supported |
| 2028 | 1.1 · Oxbow | Labwc/Wayland, arm64, Secure Boot path |
| 2029 | 2.0 · Estuary | Next Debian base, new installer, optional atomic mode |

Dates are targets, not promises. The release gates in
[`09-qa.md`](09-qa.md) matter more than the calendar.

## The build-machine reality

The current machine is a planning machine. It can write documents, run the
static site, and lint scripts. It cannot realistically build a Debian live ISO:
`live-build` needs root, a chroot, several gigabytes of packages, squashfs, and
QEMU, and a full build wants cores, RAM, and fast disk.

The plan therefore separates:

- **Now (planning machine):** documents, website, brand, tool prototypes,
  package lists, Calamares configuration sketches, test plans.
- **Later (build machine):** ISO builds, installer testing, snapshots,
  signing, hardware QA, release candidates.

[`08-build.md`](08-build.md) specifies a minimum and a recommended machine,
plus a cloud fallback. [`16-runbook.md`](16-runbook.md) is the first-day
checklist.

## The biggest risks

| Risk | Why it matters | Response |
|------|----------------|----------|
| Scope creep | Every extra desktop, app, or feature halves the QA time | Written non-goals; one edition in 1.0 |
| Build machine delay | Nothing can be released without builds | Cloud fallback; buy early; keep the plan buildable |
| Hardware gaps | A distro that does not boot on real laptops is a demo | 50-machine test target; firmware; backports guidance |
| Secure Boot | Many laptops ship with it on | Document the off switch in 1.0; signed path in 1.1 |
| Maintainer time | One person cannot do everything | Small surface, automation, honest dates |
| Trust | A new distro asking for disk access must be boring and open | Signed releases, public builds, no telemetry, disclosure policy |

## Definition of done for 1.0

1. The ISO boots on BIOS and UEFI and installs on Btrfs and ext4.
2. Encrypted installs work; dual boot is documented and tested.
3. First boot reaches the desktop on the test fleet without manual fixes.
4. Wi-Fi, audio, suspend/resume, printing, Bluetooth, and external displays
   work on the supported hardware list.
5. `current` creates and restores a snapshot; `grub-btrfs` entries boot.
6. `den` installs and removes apt and Flatpak packages.
7. `paw` completes, can be skipped, and is idempotent.
8. `riffle` switches light/dusk without broken widgets.
9. Orca, high contrast, keyboard-only install, and 125% scaling are tested.
10. Docs match the ISO. Artefacts are signed and verify with published steps.
11. There are no open release blockers.
12. A second person can reproduce the build from the runbook.

## The next ten actions

1. Finish this planning library and keep it current.
2. Put the repository under git with a public issue tracker.
3. Acquire or schedule the build machine.
4. Set up the Debian 13 build environment and CI.
5. Generate and offline-store the release signing keys.
6. Build the first unmodified scaffold ISO and boot it in QEMU.
7. Add Xfce and Riverbend branding; publish a screenshot.
8. Wire Calamares and complete a Btrfs install in a VM.
9. Implement `current` and test a real rollback.
10. Recruit three testers with old laptops.

## Read next

- Product and scope: [`01-product.md`](01-product.md)
- Visual system: [`02-identity.md`](02-identity.md)
- Technical decisions: [`03-foundation.md`](03-foundation.md)
- Build machine: [`08-build.md`](08-build.md)
- Task list: [`13-backlog.md`](13-backlog.md)
