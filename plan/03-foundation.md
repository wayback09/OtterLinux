# 03 · Technical foundation

## Base

| Layer | Choice | Why |
|-------|--------|-----|
| Distribution | Debian 13 “Trixie” stable | Long support, huge archive, standard tools |
| Archive areas | `main`, `contrib`, `non-free`, `non-free-firmware` | Wi-Fi, graphics, and microcode need firmware |
| Kernel | Debian `linux-image-amd64`, 6.12 LTS | Stable and patched; backports when hardware needs it |
| Init | systemd | Standard, documented, no surprises |
| libc | glibc (Debian default) | No musl experiment |
| Package manager | apt/dpkg | No custom package manager |
| Desktop | Xfce 4.20 | Light, familiar, plain config files |
| Display server | X11 in 1.0 | Stability first; Wayland in 1.1 |
| Login manager | LightDM + GTK greeter | Small, themeable, reliable |
| Installer | Calamares 3.3.x | Proven, brandable, encryption and dual boot |
| Bootloader | GRUB 2 | BIOS + UEFI, snapshot entries, familiar |
| Filesystem | Btrfs default; ext4 fallback | Snapshots from the boot menu |
| Audio | PipeWire + WirePlumber | Modern defaults, good Bluetooth |
| Network | NetworkManager | Wi-Fi, VPN, tray integration |
| Printing | CUPS + Avahi | Driverless printing |
| Bluetooth | BlueZ + Blueman | Simple pairing UI |
| Power | power-profiles-daemon | One switch, no vendor daemon |
| Firewall | nftables, default-deny inbound | Quiet and safe |
| MAC | AppArmor | Enabled by default |
| Updates | unattended-upgrades + `current` | Security automatic; features deliberate |
| Firmware | BIOS + UEFI from one ISO | Older machines matter |
| Architecture | x86_64 in 1.0 | arm64 planned for 1.1 |
| Secure Boot | Not supported in 1.0 | Documented; signed path in 1.1 |

### Why Debian stable

Otter is not a research project. Debian stable gives a 2-year release cadence,
a 3-year security window with LTS extensions, predictable transitions, and an
archive that already contains almost everything a desktop needs. The cost is
older software, especially the kernel. That is a trade Otter makes on purpose,
with documented backports for hardware that needs them.

### Why Xfce

- It runs well in 2 GB of RAM.
- It is configurable with plain XML and text files.
- It is familiar to anyone who has used a traditional desktop.
- It does not require a compositor, systemd user services, or a settings
  daemon to be useful.
- It can be made to look good without replacing it.

Xfce 4.20 is the version in Debian 13. Otter does not fork Xfce.

## Kernel and hardware enablement

- Ship Debian’s `linux-image-amd64` and matching `linux-headers-amd64` (headers
  are optional for users, but useful for DKMS and debugging).
- Keep the previous two kernels installed. Never remove the running kernel.
- Enable `intel-microcode` and `amd64-microcode`; load early via initramfs.
- Firmware packages: `firmware-linux`, `firmware-linux-nonfree`,
  `firmware-iwlwifi`, `firmware-realtek`, `firmware-atheros`,
  `firmware-brcm80211`, `firmware-misc-nonfree`.
- Do not enable Debian backports by default. Provide a documented path:
  `current --backports` is **not** a 1.0 command; instead document adding
  `trixie-backports` and installing a newer kernel.
- NVIDIA proprietary drivers are supported best-effort, installed explicitly
  by the user, and documented with Secure Boot implications.
- Hibernation is not supported in 1.0. Suspend/resume is supported and tested.
  A swapfile can be added manually for hibernation experiments; it is not a
  release feature.

### Firmware and Secure Boot

Secure Boot is off in 1.0. The installer and docs must say so before the user
starts, not after a failed boot. The 1.1 plan is a signed shim plus a signed
GRUB and kernel, with a documented MOK enrollment path. Do not promise it
earlier.

## Disk layouts

### UEFI + Btrfs (default)

| Partition | Size | Filesystem | Mount | Notes |
|-----------|------|------------|-------|-------|
| ESP | 512 MiB | FAT32 | `/boot/efi` | `esp` flag |
| Boot | 1 GiB | ext4 | `/boot` | Unencrypted in 1.0 |
| Root | 20–40 GiB | Btrfs | `/` | subvolume `@` |
| Home | rest | Btrfs | `/home` | subvolume `@home` |
| Snapshots | top-level Btrfs | Btrfs | not mounted | Timeshift-managed, outside `@` |
| Swap | none by default | zram | — | optional swapfile |

Btrfs subvolumes:

```
@           /
@home       /home
```

Timeshift creates and manages `/timeshift-btrfs/snapshots/` on the top-level
Btrfs volume, outside `@`. Do not mount the top level into `/`, and do not
expect a `@snapshots` subvolume: that is a snapper convention, not Timeshift’s.
`grub-btrfs` must be configured to find Timeshift snapshots (`--timeshift-auto`
or an explicit snapshot path).

Mount options:

```
noatime,compress=zstd:3,space_cache=v2,ssd,discard=async
```

Omit `ssd,discard=async` on rotational disks. Do not put plain `discard` in
`fstab`.

### UEFI + ext4 (fallback)

| Partition | Size | Filesystem | Mount |
|-----------|------|------------|-------|
| ESP | 512 MiB | FAT32 | `/boot/efi` |
| Boot | 1 GiB | ext4 | `/boot` |
| Root | 20–40 GiB | ext4 | `/` |
| Home | rest | ext4 | `/home` |

Mount options: `noatime,errors=remount-ro`.

### BIOS + Btrfs

| Partition | Size | Filesystem | Mount | Notes |
|-----------|------|------------|-------|-------|
| BIOS boot | 1 MiB | none | — | `bios_grub` flag |
| Boot | 1 GiB | ext4 | `/boot` | |
| Root | 20–40 GiB | Btrfs | `/` | `@` |
| Home | rest | Btrfs | `/home` | `@home` |

### Encryption

- LUKS2 on the root partition, covering `/` and `/home`.
- `/boot` remains unencrypted ext4 in 1.0. This keeps GRUB and initramfs
  reliable, but means kernels and initramfs are visible on disk. Say so in the
  docs.
- ESP is never encrypted.
- Use cryptsetup defaults (Argon2id) for the root container.
- Offer encryption as a checkbox, not a default. Do not force it.
- Test password entry at boot with a non-US keyboard layout.
- Suspend/resume must work with encryption enabled.

### Swap and memory

- `zram-tools` with 25% of RAM, capped at 2 GB, priority 100.
- No disk swap by default. This is a desktop, not a server.
- A swapfile is documented for users who want hibernation experiments.
- Btrfs swapfiles need `chattr +C` or a separate subvolume; do not automate it
  in 1.0.

### Size guidance

| Disk | Installer behavior |
|------|--------------------|
| < 15 GB | Refuse, explain the minimum |
| 15–24 GB | Warn; root 10 GB, home rest |
| 25–59 GB | Root 20 GB, home rest |
| ≥ 60 GB | Root 40 GB, home rest |

The installer must never silently shrink an existing partition. “Install
alongside” requires free space or an explicit shrink step with a confirmation.

## Boot chain

### UEFI

1. Firmware boots the ESP (`/boot/efi`).
2. GRUB reads `/boot/grub/grub.cfg`.
3. Kernel + initramfs load; Plymouth shows the Riverbend theme.
4. systemd starts; LightDM starts; user logs in.
5. If encryption is enabled, the initramfs asks for the LUKS passphrase before
   root mounts.

### BIOS

1. Firmware boots the `bios_grub` partition.
2. GRUB stage 1.5/2 loads from `/boot`.
3. The rest is the same.

### GRUB policy

- 5-second timeout, menu shown (`GRUB_TIMEOUT_STYLE=menu`).
- Entry order: Otter, advanced options (previous kernels), snapshots, other
  operating systems.
- Keep the previous two kernels.
- `GRUB_DISABLE_OS_PROBER=false` so Windows is detected on dual-boot systems.
- `quiet splash` by default; `Esc` shows the log.
- The GRUB theme must remain readable in text/recovery mode.
- Snapshot entries are provided by `grub-btrfs`; if it is missing, the menu
  still boots.

### Plymouth

- Custom `otter` theme: mark, two slow ripples, no marketing copy.
- Hide the text splash, but never hide errors. `Esc` toggles the log.
- Test on Intel, AMD, and NVIDIA (proprietary) graphics.
- If Plymouth fails, the system must still boot to LightDM.

### Recovery

- GRUB “Advanced options” includes a recovery mode entry.
- Snapshot entries boot the read-only snapshot.
- `current --rollback` restores from a running system.
- `otter doctor` checks bootloader, snapshots, disk, failed units, and
  firmware.
- A root shell is available from recovery mode; the root password is the user
  password on single-user installs.

## Desktop stack

| Component | Choice | Notes |
|-----------|--------|-------|
| Session | Xfce 4.20 | X11 |
| Window manager | xfwm4 | Compositing on by default |
| Panel | xfce4-panel | Top, 36 px |
| Menu | xfce4-whiskermenu-plugin | Searchable |
| Terminal | xfce4-terminal | Monospace 10 pt |
| File manager | thunar | No bulk rename plugin by default |
| Settings | xfce4-settings | Plain XML |
| Notifications | xfce4-notifyd | One at a time |
| Power | xfce4-power-manager + power-profiles-daemon | Lid suspend |
| Screenshot | xfce4-screenshooter | `Print` key |
| Clipboard | xfce4-clipman-plugin | Tray only, history off by default |
| Compositor | xfwm4 built-in | No Compton/Picom |

## System services

| Service | Default | Notes |
|---------|---------|-------|
| NetworkManager | enabled | Wi-Fi, Ethernet, VPN |
| Bluetooth | enabled | `bluetoothd` + Blueman |
| CUPS | enabled | Local printing; no remote admin |
| Avahi | enabled | mDNS for printers/scanners |
| AppArmor | enabled | Profiles loaded at boot |
| nftables | enabled | Default-deny inbound |
| systemd-timesyncd | enabled | NTP |
| fstrim.timer | enabled | Weekly TRIM |
| unattended-upgrades | enabled | Security only |
| grub-btrfsd | enabled | Snapshot menu updates |
| ssh | disabled | Not installed by default |
| avahi-daemon | enabled | Printing discovery |

No listening services by default except mDNS and IPP on the local link. No SSH.
No remote desktop. No telemetry agent.

## Network defaults

- NetworkManager manages Ethernet, Wi-Fi, and VPN.
- Wi-Fi powersave is on when on battery; off when plugged in.
- MAC address randomisation is on for Wi-Fi scanning and connections where
  the driver supports it. Document how to disable it for captive portals.
- IPv6 enabled; DHCPv6 and SLAAC accepted.
- No custom DNS by default; use the network’s DNS. `systemd-resolved` is not
  used in 1.0 (NetworkManager’s default is simpler).
- Captive portal detection is provided by NetworkManager’s connectivity check.
  The check endpoint is Debian’s, not an Otter tracker.

## Printing and scanning

- CUPS with driverless IPP everywhere.
- Avahi for discovery.
- `system-config-printer` for setup.
- `simple-scan` for scanners.
- No proprietary printer drivers preinstalled; document vendor options.
- Firewall exceptions: mDNS (5353/udp) and IPP (631/tcp) on the local link.
  Everything else inbound is denied.

## Power and thermal

- `power-profiles-daemon` exposes balanced, performance, and power-saver.
- Xfce power manager: suspend on lid close, screen blank after 5 minutes,
  suspend after 20 minutes on battery.
- No TLP by default; it conflicts with power-profiles-daemon.
- No custom fan curves or overclocking.
- `thermald` is not installed by default; Intel users can add it.
- Battery health is visible through `upower` and GNOME Disks SMART data.

## Virtual machines

Otter should boot in QEMU/KVM, VirtualBox, and VMware. Install
`spice-vdagent` only when the user asks; it is not a default package. Document
that 3D acceleration and clipboard sharing are VM features, not Otter
features.

## Performance budgets

| Metric | Target | Notes |
|--------|--------|-------|
| Idle RAM | ≤ 650 MB | After 5 minutes, no browser |
| Installed size | ≤ 9 GB | Before user files |
| ISO size | ≤ 2.8 GB | xz-compressed squashfs |
| Boot to LightDM | ≤ 15 s | SATA SSD |
| Boot to desktop | ≤ 25 s | SATA SSD |
| Install time | ≤ 15 min | SSD, default layout |
| Snapshot create | ≤ 30 s | 20 GB root |
| Snapshot restore | ≤ 90 s | 20 GB root |
| Update check | ≤ 5 s | Broadband |
| App launch (Firefox cold) | ≤ 5 s | SSD |
| Idle power | ≤ 8 W | 14-inch laptop, screen on low |

Measure with `systemd-analyze`, `free -m`, `df -h`, `time`, and `powertop`.
Record results in the QA log for each release candidate.

## Locale and time

- Installer sets locale, keyboard, timezone, and clock.
- Default live locale: `en_US.UTF-8`; keyboard `us`.
- `systemd-timesyncd` keeps time; RTC in UTC.
- Language support installed for the chosen locale plus English; do not
  install every locale by default.
- Noto fonts cover common scripts; missing glyphs are a bug, not a feature.

## What Otter does not change

- The Debian package database and apt behavior.
- The systemd unit model.
- The Linux security model (users, groups, permissions).
- The upstream Xfce configuration format.
- The GRUB config format.

If a change would make a standard Debian guide wrong, it needs a very good
reason and a documentation page.
