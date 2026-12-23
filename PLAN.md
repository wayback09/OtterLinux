# Otter Linux — Distribution Plan

**Status:** pre-alpha planning  
**Target release:** Otter Linux 1.0 “Riverbend”, October 2027  
**Base:** Debian 13 “Trixie” stable  
**Document version:** 0.1 · December 2026

> A small, calm Linux that grows on you.

---

## 1. The idea

Otter Linux is a desktop distribution for people who want a computer that
feels finished. It is built on Debian stable, dressed in a warm cream-and-teal
theme, and designed around one question:

> Can we remove something without making the day worse?

Otter is not trying to be the biggest, fastest, or most configurable desktop.
It is trying to be the one you stop noticing — in a good way. Fewer
interruptions, smaller defaults, and a safe way back when something goes
wrong.

### Who it is for

- People with a working laptop that deserves a second life.
- Curious newcomers who want Linux without a weekend of homework.
- Tinkerers who value plain config files and standard tools.
- Anyone tired of being marketed to by their own computer.

### Who it is not for

- Gaming-first setups that need the newest GPU stack on day one.
- Bleeding-edge hardware that requires a rolling kernel.
- Servers and headless fleets (Otter Core is a future netinstall, not a
  server product).
- People who want a Windows clone. Otter is proudly itself.

### Non-goals for 1.0

- No immutable/atomic root by default.
- No arm64 release (planned for 1.1).
- No signed Secure Boot path (documented clearly; planned for 1.1).
- No custom package manager, custom init, or custom kernel.
- No telemetry, accounts, or “cloud” integration.

---

## 2. Principles

1. **Calm by default.** Quiet updates, few notifications, no telemetry, no
   accounts, no dark patterns.
2. **Small on purpose.** One desktop, one installer, one app per job. Every
   default has to earn its place.
3. **Honest software.** Plain config files, standard Debian tools, readable
   scripts, and errors that explain what happened and what to do next.
4. **Reversible.** Snapshots before system changes and a boot-menu path back.
   Exploration should be safe.
5. **Built in the open.** The plan, build scripts, and decisions are public.
   Forks are welcome, not feared.
6. **Boring on purpose.** Stable base, conservative defaults, and no rewrite
   because something new is shiny.

### What “calm” means concretely

- Security updates run automatically; feature updates wait for a good moment.
- At most one persistent notification at a time.
- No sound effects by default.
- No animations longer than 250 ms.
- No first-run carousel, account prompt, or newsletter signup.
- No app badges unless the app itself sets one.
- A failed update produces one clear message and a rollback path.

---

## 3. Identity

### Name and mascot

- **Distribution:** Otter Linux
- **Mascot:** Rill, an otter holding a laptop. Rill is a mascot, not a
  product manager; the tone should stay warm, not corporate.
- **Tagline:** “A small, calm Linux that grows on you.”
- **Short form:** Otter
- **Domain:** `otterlinux.org` (planned) · current site:
  `https://wayback09.github.io/OtterLinux/`

### Release codenames

Releases are named after places water goes on its way to the sea:

| Version | Codename | Meaning |
|---------|----------|---------|
| 0.1 | Pebble | The first stone in the stream. A bootable proof. |
| 0.5 | Brook | A small toolset that runs. The Dam finds its shape. |
| 0.9 | Rapids | The public beta: faster, rougher, open to everyone. |
| 1.0 | Riverbend | Where the water settles. First stable. |
| 1.1 | Oxbow | The slower side channel: Wayland, arm64, Secure Boot. |
| 2.0 | Estuary | Where the river meets the sea. New base and installer. |

### Voice

Plain, specific, quietly playful. Say what a thing does, not how revolutionary
it is. Prefer “safe updates with a way back” over “next-generation resilience.”
River metaphors are seasoning, not the meal.

### Visual identity

- **Palette:** cream `#f4efe4`, paper `#fbf8f1`, ink `#1b2726`, river teal
  `#0f5c58`, deep teal `#0a403d`, clay `#b96643`, mint `#8fe3c9`.
- **Type:** Fraunces for display, Inter for body, system monospace for terminal
  and metadata.
- **Mark:** a simple otter face in a teal circle. It must read at 16 px.
- **Illustration:** flat, warm, limited palette, generous curves. Rill is
  friendly but not childish.
- **Wallpaper:** “Riverbend” — layered teal water, a low warm sun, subtle
  grain, no text.
- **Sound:** none by default. Optional login chime is a single soft tone.
- **Motion:** slow, small, and disabled under `prefers-reduced-motion`.

---

## 4. Editions

| Edition | Desktop | Target user | Release |
|---------|---------|-------------|---------|
| **Otter** | Xfce 4.20 / X11 | Default desktop, full app set | 1.0 |
| **Otter Drift** | Labwc / Wayland | Minimal, keyboard-first, advanced | 1.1 |
| **Otter Core** | None (netinstall) | Servers, VMs, build-your-own | 1.1 |

Only the default edition is in scope for 1.0. A second edition is not a way to
ship two half-tested products; Drift and Core arrive only after the base is
stable.

---

## 5. Technical foundation

| Layer | Choice | Why |
|-------|--------|-----|
| Base | Debian 13 “Trixie” stable | Long support, huge archive, familiar tooling |
| Kernel | Debian 6.12 LTS | Stable and patched; backports available when needed |
| Init | systemd | Standard, documented, no surprises |
| Desktop | Xfce 4.20 | Light, familiar, configurable with plain files |
| Display server | X11 in 1.0; Labwc in 1.1 | Stability first; Wayland when the session is ready |
| Login manager | LightDM + Riverbend greeter | Small, themeable, reliable |
| Filesystem | Btrfs default; ext4 fallback | Snapshots from the boot menu |
| Snapshots | Timeshift + grub-btrfs | GUI for humans, boot entries for recovery |
| Installer | Calamares | Proven, brandable, encryption and dual boot |
| Audio | PipeWire + WirePlumber | Modern defaults, good Bluetooth |
| Network | NetworkManager + nm-applet | Wi-Fi, VPN, tray integration |
| Printing | CUPS + Avahi | Works out of the box when a printer appears |
| Bluetooth | BlueZ + Blueman | Simple pairing UI |
| Power | power-profiles-daemon | One switch, no vendor daemon |
| Firewall | nftables, default-deny inbound | Quiet and safe |
| Mandatory access | AppArmor | Enabled by default; profiles for core apps |
| Updates | unattended-upgrades + `current` | Security automatic; features deliberate |
| Firmware | BIOS + UEFI from one ISO | Older machines matter |
| Architecture | x86_64 in 1.0 | arm64 planned for 1.1 |
| Secure Boot | Not supported in 1.0 | Documented plainly; signed path planned |

### Disk layout (Btrfs default)

```
/boot/efi      FAT32, 512 MiB (UEFI only)
/boot          ext4, 1 GiB (BIOS and UEFI)
/              Btrfs subvolume @, 20–40 GiB
/home          Btrfs subvolume @home, rest of disk
/.snapshots    Btrfs subvolume @snapshots
swap           zram by default; optional swapfile
```

- Compression: `zstd:3` on `/` and `/home` if the installer detects a
  reasonable CPU.
- `noatime` on Btrfs mounts.
- Timeshift snapshots `@` before every system change; optional home snapshots
  are opt-in.
- ext4 installs are fully supported; `current` detects the filesystem and
  explains that rollback is unavailable.

### Installer flow (Calamares)

1. Language and keyboard.
2. Wi-Fi (optional; can be skipped).
3. Disk selection with three clear choices: **Erase disk**, **Install
   alongside**, **Manual**.
4. Filesystem: Btrfs + snapshots (default) or ext4; encryption checkbox.
5. User account; no online account, no password recovery service.
6. Summary written in plain language, including exactly which disk will be
   changed.
7. Install, then a single “Restart into Otter” button.

The installer must never silently erase a disk. Destructive actions require the
disk name to be shown and confirmed.

### Boot experience

- GRUB with a Riverbend theme and a five-second timeout.
- Boot menu includes current system, snapshots, and previous kernels.
- `quiet splash` by default; `Esc` shows the verbose log.
- Failed boot falls back to the previous kernel automatically.

---

## 6. Desktop defaults

- **Panel:** top, 36 px, Whisker menu on the left, then workspaces and window
  buttons, with the tray and clock on the right.
- **Dock:** optional, off by default. One command in Settings to enable.
- **Desktop icons:** off by default.
- **Window buttons:** close/maximize/minimize on the right; layout is a setting.
- **Theme:** Riverbend light by default; dusk (dark) is first-class.
- **Wallpaper:** `riverbend.svg`, one per theme; no slideshow.
- **Fonts:** Inter 10.5 pt for UI, monospace 10 pt for terminal.
- **Scaling:** 100% and 125% tested; fractional scaling is not claimed.
- **Accessibility:** Orca installed, high-contrast theme included, large-text
  toggle, keyboard-only install path.
- **Keyboard shortcuts:** `Super` menu, `Super+T` terminal, `Super+E` files,
  `Super+L` lock, `Print` screenshot, `Super+←/→` tile.

### Default app set

| Job | Default | Notes |
|-----|---------|-------|
| Web | Firefox ESR | No snap, no account, long support |
| Mail | Thunderbird | Local-first |
| Office | LibreOffice Writer, Calc, Impress | Full suite for familiarity; open decision |
| Video | Celluloid | mpv backend, simple UI |
| Music | Rhythmbox | Local library first |
| Images | GIMP | Full editor; lighter viewer included |
| PDF | Evince | Fast, accessible |
| Text | Mousepad | Plain and quick |
| Archives | File Roller | Standard |
| Screenshots | Xfce4 Screenshooter | Bound to Print |
| Disks | GNOME Disks | Partition and SMART basics |
| Backups | Timeshift | System snapshots; home backup separate |
| Passwords | KeePassXC (optional) | Not installed by default; recommended in paw |
| Apps | GNOME Software + Flathub | Flathub is opt-in during first run |

Not installed by default: games, extra themes, cloud sync clients, telemetry
agents, vendor daemons, and anything that requires an account to be useful.

---

## 7. The Dam — Otter tooling

Five small tools, packaged as `otter-tools` and installed by default. They are
wrappers over standard Debian mechanisms, not a new package manager.

### `paw` — first splash

Runs once on first login. Connects Wi-Fi, offers Flathub, takes an initial
snapshot, and asks which theme to use. Can be skipped with `paw --skip` and
rerun at any time.

### `den` — install things

One command across apt and Flatpak.

```sh
den search notes
den add gimp
den add --flatpak org.keepassxc.KeePassXC
den remove gimp
den list
```

Behaviour: prefer a native Debian package, fall back to Flathub, say which one
was chosen, and stop before changing core libraries without confirmation.

### `current` — safe updates

```sh
current --check        # what is waiting?
current                # snapshot, then update
current --snapshots    # list restore points
current --rollback     # restore the last snapshot
```

Snapshots are named `before-update-YYYY-MM-DD`. If a reboot is needed, Otter
says so once, quietly, and waits. Config lives in `/etc/otter/current.conf`.

### `otter` — say hello

```sh
otter            # short system summary
otter doctor     # bootloader, snapshots, disk, failed units, firmware
otter logs       # recent Otter and system errors
otter about      # version, licence, credits
```

### `riffle` — change the mood

```sh
riffle                # show current theme
riffle light
riffle dusk
riffle accent clay
```

Updates GTK, Qt, terminal, wallpaper, and GRUB background together. Some open
apps keep old colours until restart; Otter names them.

### Tool implementation rules

- Shell or Python only; no compiled daemon for 1.0.
- Every command has `--help`, a man page, and a friendly error message.
- No network access except apt/Flatpak and the signed update metadata.
- No telemetry, not even “anonymous” counters.
- Config is plain text under `/etc/otter/` and `~/.config/otter/`.

---

## 8. Release engineering

### Repositories

| Repo | Contents |
|------|----------|
| `otterlinux/otter` | Build config, tools, branding, docs, ISO pipeline |
| `otterlinux/website` | This site |
| `otterlinux/tools` | The Dam, packaged separately if needed |
| `otterlinux/brand` | Logo, mascot, wallpapers, theme sources |

### Build pipeline

1. Lint the tools and build config.
2. Build the ISO with `live-build` in a pinned Debian 13 container.
3. Boot it in QEMU: live session, installer, first boot, snapshot restore.
4. Sign the ISO and checksums with minisign.
5. Publish to mirrors and a torrent; update signed release metadata.

### Artefacts per release

- `otter-X.Y-codename-amd64.iso`
- `.sha256`
- `.minisig`
- `.torrent`
- `Release` metadata signed with the project key
- Release notes and upgrade guide

### Channels

- `stable` — default; tested releases.
- `preview` — release candidates and backports, opt-in.
- `edge` — Debian backports and experimental tools, never recommended in paw.

### Package repositories

- Otter tools and branding in a signed apt repo at `repo.otterlinux.org`.
- Debian packages for `otter-tools`, `otter-branding`, `otter-meta`.
- No third-party PPAs. Flatpak comes from Flathub, opt-in.
- Repository signing key rotated on a published schedule.

### Versioning and support

- `MAJOR.MINOR.PATCH`; codename per minor.
- Each stable release: **3 years of security updates**.
- Upgrade in place to the next minor; major upgrades documented and tested.
- No forced rebases. A user can stay on 1.0 for its full window.

---

## 9. Quality bar

### Install matrix

- BIOS and UEFI.
- Btrfs and ext4.
- Encrypted and unencrypted.
- 2 GB and 4 GB RAM.
- English and at least one non-English locale.
- Real hardware, not only virtual machines.

### Release candidate checklist

- [ ] Live session boots on BIOS and UEFI.
- [ ] Installer completes on each matrix combination.
- [ ] First boot reaches the desktop without manual fixes.
- [ ] Wi-Fi, audio, suspend/resume, and printing work on the test fleet.
- [ ] `current` creates and restores a snapshot.
- [ ] `den` installs and removes both apt and Flatpak packages.
- [ ] `paw` completes and can be skipped.
- [ ] `riffle` switches light/dark without broken widgets.
- [ ] Accessibility: Orca starts, high contrast works, keyboard-only install.
- [ ] Docs match the ISO.
- [ ] Signed artefacts verify with published instructions.
- [ ] No open release blockers.

### Target hardware list

At least 50 machines before 1.0, weighted toward:

- ThinkPad T/X/L series (2013–2022).
- Dell Latitude and XPS.
- HP EliteBook and ProBook.
- Older Intel NUCs and AMD mini-PCs.
- One or two ARM devices for future notes (not 1.0 support).

---

## 10. Security and privacy

- AppArmor enabled; profiles for Firefox, Thunderbird, and core services.
- nftables default-deny inbound; no listening services by default.
- Automatic security updates; feature updates deliberate.
- Full-disk encryption offered, not forced.
- Signed ISOs and checksums; public verification instructions.
- A public security contact and a 90-day disclosure policy before 1.0.
- No telemetry, crash pings, or accounts.
- Privacy policy: “Otter Linux does not collect, transmit, or sell any personal
  data. There is no telemetry.”
- Secrets: no keys in the repo; release signing keys offline or in a hardware
  token.
- Supply chain: pinned build container, checksummed downloads, signed metadata.

---

## 11. Accessibility and localisation

- Orca screen reader installed and working in the live session.
- High-contrast and large-text themes included.
- Keyboard-only install and first-run paths tested.
- Focus visible everywhere; no keyboard traps.
- Contrast target: WCAG AA for text and controls.
- English first; community translations via Weblate.
- Noto fonts for broad script coverage.
- Documentation translated after the English text stabilises.

---

## 12. Community and governance

- **Now:** benevolent dictator (the maintainer) with a public decision log.
- **Later:** a small steering group once there are regular contributors.
- **Code of conduct:** Contributor Covenant 2.1.
- **Contributions:** DCO sign-off, no CLA.
- **Decisions:** written in the repo; significant changes get a short RFC.
- **Translations:** Weblate, reviewed by native speakers.
- **Support:** community forum and issue tracker; no paid tier.
- **Money:** hosting and signing costs only; no venture funding, no ads.

### Licensing

| Asset | Licence |
|-------|---------|
| Distribution code, build scripts, The Dam | GPL-3.0-or-later |
| Website | MIT |
| Documentation | CC BY-SA 4.0 |
| Name, logo, original artwork | CC BY-SA 4.0 (trademark policy to follow) |
| Upstream packages | Their own licences |

Otter Linux is independent and not affiliated with Debian. Debian is a
registered trademark of Software in the Public Interest.

---

## 13. Roadmap

| When | Milestone | Deliverables |
|------|-----------|--------------|
| Dec 2026 | Phase 0 · Source | Plan, brand, site, live-build scaffold |
| Feb 2027 | 0.1 · Pebble | Bootable live ISO, Xfce, Calamares, branding |
| Apr 2027 | 0.5 · Brook | The Dam v1, snapshots, Flathub, first-run |
| Jul 2027 | 0.9 · Rapids | Public beta, docs, translations, QA matrix |
| Oct 2027 | 1.0 · Riverbend | Stable, signed ISOs, mirrors, 3-year support |
| 2028 | 1.1 · Oxbow | Labwc/Wayland, arm64, Secure Boot path |
| 2029 | 2.0 · Estuary | Next Debian base, new installer, optional atomic mode |

Dates are targets, not promises. A release slips rather than ships untested.

---

## 14. Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Scope creep | High | One desktop, one installer, written non-goals |
| Hardware gaps | High | Public test matrix, firmware docs, backports option |
| Secure Boot | Medium | Document clearly in 1.0; signed path in 1.1 |
| Maintainer time | High | Small surface, automation, contributors, honest dates |
| Trust and security | High | Signed releases, public builds, no telemetry, disclosure policy |
| Legal / trademark | Medium | Clear disclaimer, GPL compliance, trademark policy |
| Documentation drift | Medium | Docs reviewed against every release candidate |
| Mirror bandwidth | Low | Torrent first, community mirrors, static site |

---

## 15. Open decisions

1. **Office suite:** full LibreOffice vs Writer/Calc-only. *Leaning: full, for
   familiarity.*
2. **Wayland timing:** Labwc in 1.0 vs 1.1. *Leaning: 1.1, for stability.*
3. **arm64:** 1.0 vs 1.1. *Leaning: 1.1, to keep QA honest.*
4. **Secure Boot:** custom key enrollment vs signed shim. *Reviewing both for
   1.1.*
5. **App store:** GNOME Software vs a smaller Flatpak-only front end.
   *Leaning: GNOME Software for 1.0.*
6. **Mascot name:** Rill vs simply “the Otter.” *Leaning: Rill, used sparingly.*
7. **Default browser:** Firefox ESR vs a lighter WebKit browser. *Leaning:
   Firefox ESR, for compatibility and long support.*

---

## 16. Build it today

The repository includes a deliberately small `live-build` scaffold. It is not
yet a release pipeline; it is a starting point that can produce a test image.

### Dependencies (Debian 13)

```sh
sudo apt install live-build debootstrap squashfs-tools xorriso \
  isolinux syslinux-common syslinux-efi grub-pc-bin grub-efi-amd64-bin \
  mtools dosfstools qemu-system-x86
```

### Build

```sh
git clone https://github.com/wayback09/OtterLinux.git
cd otter
sudo ./distro/scripts/build-iso.sh
```

### Test in QEMU

```sh
sudo ./distro/scripts/test-qemu.sh
```

### Write to a USB

```sh
lsblk
sudo dd if=distro/build/otter-*.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

### First build milestone

A successful first milestone is modest: the live session boots, Xfce starts,
the Riverbend wallpaper appears, and `otter` runs from a terminal. The
installer comes next.

---

## 17. Repository layout

```
otterlinux/
├── PLAN.md                 # this document
├── README.md               # project overview and quick start
├── site/                   # built static website
├── src/                    # website source (shell + page bodies)
├── tools/
│   └── build_site.py       # renders src/ into site/
├── distro/
│   ├── live-build/         # live-build configuration
│   ├── scripts/            # build and QEMU helpers
│   └── README.md           # build notes
└── docs/                   # longer-form docs, as they appear
```

---

## 18. Immediate next steps

1. Put the project in a git repository with a public issue tracker.
2. Build the first live ISO on a Debian 13 machine and boot it in QEMU.
3. Replace the scaffold’s placeholder branding with the Riverbend theme.
4. Wire Calamares and test a Btrfs install in a VM.
5. Implement `current` on top of Timeshift and test a rollback.
6. Publish the first development screenshot and a short status note.
7. Recruit three testers with old laptops.
8. Write the security disclosure policy before the first public alpha.

---

*Otter Linux is an independent project. It is not affiliated with Debian, the
Xfce project, or any otter sanctuary. Be kind to the river.*
