# 04 · Installer

## Goals

1. A first-time user can install Otter without reading a guide.
2. A cautious user can keep Windows and install alongside it.
3. An advanced user can partition manually, encrypt, and choose ext4.
4. No destructive action happens without showing the exact disk and asking for
   confirmation.
5. The installed system boots, reaches LightDM, and works on first boot.

## Non-goals for 1.0

- Unattended or OEM installs.
- RAID, LVM-by-default, ZFS, or network boot installation.
- Shrinking NTFS automatically.
- Resuming an interrupted install.
- Installing to an SD card as a supported target.
- A custom installer. Calamares is the installer.

## Calamares

- Version: Debian 13’s Calamares 3.3.x.
- Package: `calamares` plus `calamares-settings-otter`.
- Do **not** install `calamares-settings-debian`; it brings Debian branding and
  module defaults that fight ours.
- Config lives in `/etc/calamares/` inside the live image.
- The installer is removed from the target system after installation.

### File layout

```
/etc/calamares/
├── settings.conf
├── branding/
│   └── otter/
│       ├── branding.desc
│       ├── show.qml
│       ├── logo.png
│       ├── welcome.png
│       └── stylesheet.qss
├── modules/
│   ├── welcome.conf
│   ├── locale.conf
│   ├── keyboard.conf
│   ├── partition.conf
│   ├── users.conf
│   ├── summary.conf
│   ├── finished.conf
│   ├── bootloader.conf
│   ├── displaymanager.conf
│   ├── networkcfg.conf
│   ├── removeuser.conf
│   ├── shellprocess.conf
│   └── contextualprocess.conf
└── otter/
    ├── post-install.sh
    └── first-boot.sh
```

## Flow

### 1. Welcome

- Otter mark, product name, version.
- One sentence: “This will install Otter Linux 1.0 on this computer.”
- Language selector.
- “Release notes” link opens the local release notes page, not the network.
- No carousel, no newsletter, no “join our community” gate.

### 2. Locale

- Language, region, timezone.
- Default from the live session, falling back to `en_US.UTF-8` and UTC.
- Show the timezone map; keyboard-only navigation works.
- Install the selected locale plus English; do not install every locale.

### 3. Keyboard

- Layout picker with a test field.
- Default `us`; remember the live session choice.
- Warn if the LUKS passphrase will be typed with a non-US layout.

### 4. Disk

Three clear choices, in this order:

1. **Erase disk and install Otter** — default for a blank machine.
2. **Install alongside** — only shown when another OS or free space is found.
3. **Manual partitioning** — for people who know what they want.

#### Erase disk

- Disk selector shows model, size, serial, and current contents.
- Filesystem: **Btrfs (recommended)** or **ext4**.
- Encryption checkbox: “Encrypt the system (you will choose a passphrase).”
- Summary line: “This will erase **/dev/nvme0n1** (Samsung SSD 980, 1 TB).”
- A typed confirmation is required for erase: the user types `ERASE`.
- The installer never erases a disk because of a default selection alone.

#### Install alongside

- Detect Windows, macOS, Linux, and free space.
- If Windows is present:
  - Warn that Windows Fast Startup and BitLocker must be disabled first.
  - Do not attempt to unlock or resize BitLocker.
  - Offer a slider only when there is unallocated space or a shrinkable
    partition.
- If the disk is full, explain that manual partitioning or an external disk is
  required. Do not guess.
- The bootloader installs to the existing ESP and adds an Otter entry; do not
  overwrite the Windows bootloader.

#### Manual partitioning

- Show all disks and partitions.
- Require:
  - UEFI: an EFI system partition mounted at `/boot/efi` (FAT32, ≥ 300 MiB).
  - BIOS: a `bios_grub` partition (1 MiB) when using GPT.
  - `/boot` ext4, ≥ 1 GiB.
  - `/` Btrfs or ext4.
  - Optional `/home`.
- Refuse to install without a root filesystem.
- Refuse to format a partition that is mounted or in use.
- Warn before formatting any partition containing data.
- Support LUKS2 on root; `/boot` stays unencrypted in 1.0.
- Do not offer LVM or RAID presets in 1.0. Manual LVM is possible but
  unsupported and documented as such.
- ZFS is not supported.

#### Btrfs layout

The target layout must be Timeshift-compatible:

```
@           /
@home       /home
```

Timeshift stores snapshots at `/timeshift-btrfs/snapshots/` on the top-level
Btrfs volume, outside `@`. Do not create a `@snapshots` subvolume; that is a
snapper convention.

**Known risk:** Calamares 3.3 does not create these subvolumes consistently on
its own. Phase 2 must prove one of these approaches in a VM before Btrfs is
declared the default:

- A small custom Calamares module that creates and mounts the subvolumes.
- A post-partition `shellprocess` step that converts the fresh filesystem
  before unpacking.
- Debian’s `calamares-settings-debian` layout, adapted and tested.

Do not ship “Btrfs default” until snapshot creation and `grub-btrfs` boot
entries work on a real install.

#### Encryption

- LUKS2, root partition only, `/boot` separate and unencrypted.
- Passphrase minimum: 8 characters, with a visible strength hint. Do not
  enforce arbitrary composition rules.
- Confirm the passphrase.
- Explain: “If you forget this passphrase, the data cannot be recovered.”
- Test with a non-US keyboard layout.
- No TPM unlock, no keyfile, no recovery key in 1.0. Document how to add a
  second passphrase with `cryptsetup` for advanced users.

### 5. User

- Full name, username, hostname.
- Default hostname: `otter`; validate RFC 1123.
- Default shell: `/bin/bash`.
- User is added to `sudo`, `audio`, `video`, `plugdev`, `netdev`, `bluetooth`,
  `lpadmin`, and `scanner` as appropriate.
- Autologin: **off** on the installed system.
- Root password: locked by default; the user uses `sudo`. Offer an optional
  “set a root password” disclosure for advanced users.
- No online account, no password recovery service, no security questions.
- Password hint is local only and optional; it is stored in the user’s own
  notes, not in a cloud.

### 6. Summary

Plain language, not a wall of partition jargon:

```
Otter Linux 1.0 “Riverbend” will be installed on:

  Disk:      /dev/nvme0n1 (Samsung SSD 980, 1 TB)
  Layout:    Erase disk, Btrfs with snapshots
  Encryption: yes (LUKS2)
  User:      Alex (alex)
  Hostname:  otter
  Locale:    English (United States)
  Keyboard:  English (US)
  Timezone:  Europe/London

This will erase the disk. There is no undo.
```

- “Install” is the primary button.
- “Back” works until the install starts.
- No pre-checked “send anonymous statistics” box. There is no statistics.

### 7. Install

- Show progress by step: partitioning, formatting, copying, bootloader,
  finishing.
- A “Show details” panel exposes the log.
- Cancel is allowed before partitioning; after partitioning, cancel warns that
  the disk has been changed.
- The installer must not appear frozen during squashfs extraction. Show
  progress and a spinner.
- On failure: show the log path, a plain explanation, and a rescue shell. Do
  not reboot automatically.

### 8. Finished

- One primary button: **Restart into Otter**.
- Secondary link: “Show installation log”.
- Do not offer “Continue testing the live session” as the primary action.
- Remove the install media prompt: “Remove the USB stick, then press Enter.”

## Post-install steps

These run inside the target chroot before the installer exits:

1. Write `/etc/fstab` with UUIDs and Btrfs subvolume options.
2. Set hostname, hosts file, machine-id.
3. Generate locale and keyboard configuration.
4. Copy network connections from the live session (optional, user-visible).
5. Install and configure GRUB:
   - `GRUB_TIMEOUT=5`
   - `GRUB_TIMEOUT_STYLE=menu`
   - `GRUB_DISABLE_OS_PROBER=false`
   - Otter theme
   - snapshot entries via `grub-btrfs`
6. Rebuild initramfs with firmware and microcode.
7. Configure LightDM: no autologin on the installed system.
8. Enable services: NetworkManager, Bluetooth, CUPS, Avahi, AppArmor,
   nftables, fwupd, grub-btrfsd, fstrim.timer, unattended-upgrades.
9. Configure Timeshift for Btrfs:
   - mode: Btrfs
   - snapshots stored at `/timeshift-btrfs/snapshots` (top-level volume)
   - exclude `/home` by default
   - schedule: pre-update always; daily 5; weekly 2; boot 3
   - create the first snapshot on first boot, not during install
10. Create the first-run autostart entry for `paw`.
11. Remove live-only packages: `calamares`, `live-boot`, `live-config`,
    `live-tools`, `live-boot-initramfs-tools`.
12. Remove the live user (`live`) and its home.
13. Clear logs, apt lists, shell history, and random seed from the target.
14. Set permissions on `/etc/otter/` and `/usr/local/bin/` tools.
15. Run `update-grub`, `update-initramfs -u`, and `fc-cache -f`.

**First snapshot:** Do not create it inside the installer. The target’s root is
not yet the running system, and Timeshift expects a booted system. `paw` creates
the first snapshot after the first login and says so.

## Branding

- Product: `Otter Linux`
- Version: `1.0 “Riverbend”`
- Window title: `Install Otter Linux`
- Colors: cream background, teal accents, clay only for warnings.
- Fonts: Fraunces for headings, Inter for body, packaged in the live image.
- Logo: otter face, 128×128 PNG and SVG.
- Welcome image: Rill with a laptop, not a stock photo.
- No Debian branding except a required “Based on Debian” line in the about
  panel.
- Slideshow: optional in 1.0. If present, 3 slides, no autoplay audio, and a
  pause control.

## Error handling

| Failure | Behavior |
|---------|----------|
| Disk is too small | Refuse before partitioning; explain minimum |
| No EFI partition on UEFI | Offer to create one; explain 512 MiB |
| ESP is FAT16 or too small | Refuse; explain |
| Existing LUKS volume | Ask for passphrase only if the user chooses to reuse it |
| Network fails | Installation continues offline; apps install later |
| Package copy fails | Stop; show log; leave a rescue shell |
| Bootloader fails | Stop; show log; do not claim success |
| Post-install script fails | Stop; show which step; keep the target mounted for rescue |

Logs: `/var/log/calamares.log` in the live session; a copy is written to
`/var/log/otter-install.log` on the target.

## Testing

### QEMU matrix (minimum)

| Test | Firmware | Disk | Encryption | Result |
|------|----------|------|------------|--------|
| 1 | UEFI | 40 GB virtio | no | boots, installs, reboots |
| 2 | BIOS | 40 GB virtio | no | boots, installs, reboots |
| 3 | UEFI | 40 GB virtio | yes | passphrase, boots |
| 4 | UEFI | 15 GB virtio | no | warns, installs minimally |
| 5 | UEFI | 8 GB virtio | no | refuses |
| 6 | UEFI | 60 GB + free space | no | alongside install |
| 7 | UEFI | manual Btrfs | yes | subvolumes correct |
| 8 | UEFI | ext4 | no | installs, no snapshots |
| 9 | UEFI | 2 GB RAM | no | installs (slowly) |
| 10 | UEFI | 4 GB RAM | no | installs comfortably |

### Real hardware (minimum)

- One ThinkPad (Intel Wi-Fi).
- One Dell or HP (Realtek/Atheros Wi-Fi).
- One machine with NVIDIA graphics.
- One BIOS-only machine.
- One machine with Windows 11 dual boot.

### Acceptance criteria

- Every QEMU test completes without a manual fix.
- Erase requires typed confirmation.
- The disk shown in the summary is the disk that is changed.
- Encrypted install asks for the passphrase on first boot and resumes.
- Installed system reaches LightDM and logs in.
- `/etc/fstab`, subvolumes, and snapshot config are correct.
- `current` can create and restore a snapshot after install.
- GRUB shows Otter, previous kernel, snapshots, and Windows when present.
- The installer log is available after a failure.
- Keyboard-only install works. Orca starts in the live session.
- No live user or live packages remain on the target.

## Open questions

1. Can Calamares 3.3 create Btrfs subvolumes reliably, or do we need a custom
   module? **Blocks Btrfs default.**
2. Does `install alongside` work safely with Windows 11 BitLocker? **Assume
   no; document BitLocker off.**
3. Do we need a separate `/boot` when unencrypted, or can GRUB read `/boot`
   from Btrfs? **Separate ext4 is simpler and supported.**
4. Should the installer offer a swapfile for hibernation? **Not in 1.0.**
5. Should the installer copy Wi-Fi credentials to the target? **Offer it;
   default off for privacy.**
