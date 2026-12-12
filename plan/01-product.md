# 01 · Product

## The promise

Otter Linux is the desktop you stop noticing. It boots, it works, it updates
quietly, and when something goes wrong there is a way back. It does not ask for
an account, a subscription, or attention.

The promise is not “the best Linux.” It is “a small, calm Linux that grows on
you.”

## Who it is for

### 1. The laptop rescuer

Has a 2016–2021 laptop that still works. Windows feels heavy, and mainstream
Linux guides assume too much. They want a live USB that boots, a clear
installer, working Wi-Fi, and a desktop that looks like someone cared.

**Job:** “Give this machine another four years without turning it into a
project.”

### 2. The cautious newcomer

Has heard Linux is good but is afraid of breaking something. Wants familiar
apps, a visible way back, and documentation written in plain language.

**Job:** “Let me try Linux without gambling my files or my weekend.”

### 3. The tired tinkerer

Knows their way around a terminal. Is tired of dashboards, telemetry, and
distros that change direction every release. Wants plain config files, standard
tools, and defaults that do not fight back.

**Job:** “Give me a stable base I can understand and change on purpose.”

### 4. The small repair shop or school

Installs machines for other people. Needs predictable defaults, offline
installation, clear licensing, and a system that does not generate support
calls.

**Job:** “Give me a repeatable install I can hand to someone else.”

## Who it is not for

- **Gaming-first users** who need the newest kernel, Mesa, and NVIDIA stack on
  release day. Otter will run games; it will not chase gaming hardware.
- **Bleeding-edge hardware owners** who need a rolling kernel every month.
- **Server operators.** Otter Core is a future netinstall, not a server
  product. Use Debian.
- **Windows refugees who want Windows.** Otter is familiar where it helps,
  different where it matters.
- **Tiling-WM minimalists** who want a 200 MB system with no GUI installer.
  Otter Drift is a future edition, and still not that.
- **Organisations needing fleet management, SSO, or paid support.** Those are
  not 1.0 features and may never be.

## Jobs to be done

| Job | 1.0 response | Not in 1.0 |
|-----|--------------|------------|
| Try Linux safely | Live session, no install required | Persistence mode |
| Install without fear | Calamares, plain-language summary, erase confirmation | Automated/unattended install |
| Recover from a bad update | Pre-update snapshot, GRUB snapshot entries, `current --rollback` | Automatic boot-count fallback |
| Find and install software | `den`, GNOME Software, Flathub opt-in | A custom app store |
| Keep the system updated | Security updates automatic; `current` for the rest | Automatic feature upgrades |
| Understand the machine | `otter`, `otter doctor`, `otter logs` | A monitoring daemon |
| Change the mood | `riffle` light/dusk | Per-app theme editor |
| Get help | Docs site, man pages, `--help`, forum | Paid support |

## Product principles

1. **Calm by default.** Few interruptions, no telemetry, no accounts, no
   badges unless the app sets them.
2. **Small on purpose.** One desktop, one installer, one app per job. Every
   default earns its place.
3. **Honest software.** Plain config files, standard Debian tools, readable
   scripts, and errors that say what happened and what to do.
4. **Reversible.** Snapshot before system changes; keep the previous kernel;
   make exploration safe.
5. **Built in the open.** Plan, scripts, and decisions are public. Forks are
   welcome.
6. **Boring on purpose.** Stable base, conservative defaults, no rewrite
   because something is shiny.

## What “calm” means in measurable terms

- At most one persistent notification at a time.
- No sound effects by default; no startup chime.
- No animation longer than 250 ms.
- No first-run carousel, account prompt, newsletter, or survey.
- No app badges unless the app itself sets one.
- Security updates install automatically; feature updates wait for `current`.
- A failed update produces one clear message and a rollback path.
- The desktop idle uses ≤ 650 MB of RAM on a clean boot.
- Boot to desktop ≤ 25 seconds on a SATA SSD, ≤ 45 seconds on a 5400 rpm HDD.

## Success metrics for 1.0

These are engineering metrics, not growth metrics. There is no telemetry, so
they are measured in the lab and through opt-in reports.

| Metric | Target | How measured |
|--------|--------|--------------|
| Install completion on test matrix | ≥ 95% | QA log |
| First boot to desktop without manual fix | 100% on supported list | QA log |
| Idle RAM | ≤ 650 MB | `free -m` after 5 minutes |
| ISO size | ≤ 2.8 GB | `ls -lh` |
| Installed size | ≤ 9 GB | `df` after install |
| Boot time (SSD) | ≤ 25 s | `systemd-analyze` |
| Snapshot create | ≤ 30 s for a 20 GB root | `time current` |
| Snapshot restore | ≤ 90 s for a 20 GB root | `time current --rollback` |
| Update check | ≤ 5 s on broadband | `time current --check` |
| Open release blockers at 1.0 | 0 | Tracker |
| Critical security issues open at release | 0 | Tracker |
| Docs pages matching shipped behaviour | 100% | Release checklist |

## Scope for 1.0

### In

- One edition: Otter, Xfce 4.20, X11.
- x86_64, BIOS and UEFI.
- Calamares installer, Btrfs default, ext4 fallback, LUKS encryption.
- Timeshift snapshots and `grub-btrfs` boot entries.
- The Dam: `paw`, `den`, `current`, `otter`, `riffle`.
- The default app set in [`05-desktop.md`](05-desktop.md).
- English UI and documentation; at least two additional locales tested.
- Signed ISO, checksums, torrent, static download page.
- 3-year security support.

### Out

- arm64, Wayland, Secure Boot signing, Otter Drift, Otter Core.
- Immutable/atomic root.
- Custom package manager, init, kernel, or bootloader.
- Snap support.
- Telemetry, accounts, cloud sync, AI assistants.
- Gaming tweaks, overclocking, RGB control.
- Server roles.
- Paid support.
- Automatic partitioning without confirmation.
- Unattended/OEM installs (revisit for 1.1).

## Constraints

- **One maintainer at the start.** Every feature has a maintenance cost after
  release. Prefer configuration over code, Debian packages over forks.
- **No build machine yet.** Planning must produce artifacts that survive the
  wait: specs, configs, prototypes, tests, and a runbook.
- **No budget for a data centre.** Hosting, domains, signing, and a test fleet
  must stay small. Torrent-first distribution.
- **Debian stable is the contract.** If Debian does not package it, it needs a
  very good reason to enter Otter.
- **Legal caution.** No Debian trademarks in the product name; clear
  disclaimers; GPL compliance; no proprietary firmware beyond Debian’s
  non-free-firmware archive.

## Product risks

| Risk | Signal | Response |
|------|--------|----------|
| “Just add one more app” | ISO grows, QA matrix grows | Default app list is closed for 1.0 |
| “Wayland now” | Xfce session bugs | X11 in 1.0; Drift in 1.1 |
| “Support every laptop” | Endless firmware issues | Published supported list; backports guidance |
| “Make it pretty later” | Branding blocks release | Theme work starts in Phase 0 |
| “We need a community platform” | Maintainer time disappears | Forum + issue tracker only |

## Glossary

- **The Dam** — the five Otter tools.
- **Rill** — the otter mascot.
- **Riverbend** — the 1.0 release and the default visual theme.
- **Dusk** — the dark variant of Riverbend.
- **The current** — the update tool, and the river metaphor for release flow.
- **Pebble, Brook, Rapids, Oxbow, Estuary** — the release codenames.
