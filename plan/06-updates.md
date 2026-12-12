# 06 · Updates, snapshots, and recovery

## The model

Otter separates three kinds of change:

1. **Security updates** — small, frequent, automatic.
2. **Feature and package updates** — deliberate, run through `current`, always
   preceded by a snapshot.
3. **Release upgrades** — 1.0 to 1.1, documented, tested, never forced.

The user is never asked to reboot in the middle of their work. A required
reboot is mentioned once, quietly, and can wait.

## Repositories

### Debian

| Suite | Purpose | Enabled |
|-------|---------|---------|
| `trixie` | Stable base | yes |
| `trixie-updates` | Point updates | yes |
| `trixie-security` | Security | yes |
| `trixie-backports` | Newer kernels/drivers | no; documented opt-in |
| `trixie-proposed-updates` | Pre-release testing | no |

### Otter

| Suite | Purpose | Enabled |
|-------|---------|---------|
| `riverbend` | Otter 1.0 tools, branding, meta packages | yes |
| `riverbend-preview` | Test builds of Otter packages | no; opt-in |
| `riverbend-edge` | Maintainer-only experiments | no; unsupported |

The Otter repository is signed. The key is shipped in `otter-keyring` and
installed at `/usr/share/keyrings/otter-archive-keyring.gpg`. Sources use
`signed-by`, never `trusted=yes`.

### Pinning

- Debian stable: 500.
- Otter stable: 500.
- Otter preview: 100; install explicitly with `apt install -t
  riverbend-preview <pkg>`.
- Backports: 100; never automatic.
- No third-party PPAs. Flatpak comes from Flathub, opt-in.

## Automatic security updates

`unattended-upgrades` is enabled for `trixie-security` only.

Configuration:

```
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
Unattended-Upgrade::Allowed-Origins {
  "Debian:stable-security";
};
Unattended-Upgrade::Automatic-Reboot "false";
Unattended-Upgrade::Remove-Unused-Dependencies "false";
Unattended-Upgrade::MinimalSteps "true";
```

Rules:

- No automatic feature updates.
- No automatic reboot.
- No automatic removal of packages.
- If a reboot is required, write `/var/run/reboot-required` and let the tray
  show one quiet hint.
- A daily Timeshift snapshot provides a safety net for automatic security
  updates. Do not snapshot on every small security update; that would fill the
  disk.
- Logs: `journalctl -u unattended-upgrades` and
  `/var/log/unattended-upgrades/`.

## `current`

`current` is the human-facing update tool. Full CLI details are in
[`07-the-dam.md`](07-the-dam.md). Behaviour:

```
current --check          # what is waiting?
current                  # snapshot, then update
current --snapshots      # list restore points
current --rollback       # choose and restore a snapshot
current --no-snapshot    # update without a snapshot (discouraged)
```

Default flow:

1. Acquire the update lock. If another package manager is running, say so and
   stop.
2. Check free space. Require at least 2 GB plus an estimate for the snapshot.
3. `apt update`; list the changes in plain language (security, features,
   kernel, removals).
4. Ask for confirmation unless `--yes`.
5. Take a Timeshift snapshot named `before-update-YYYY-MM-DD-HHMM`.
6. If the snapshot fails, **stop**. Do not update without a safety net unless
   `--no-snapshot` was explicit.
7. Run `apt full-upgrade`.
8. Update Flatpak apps if Flatpak is enabled and the user chose it.
9. Run `needrestart -r l`? No: keep it simple. If a reboot is needed, say so
   once.
10. Print a short result, including the snapshot name and the rollback command.

Exit codes:

| Code | Meaning |
|------|---------|
| 0 | success, no reboot required |
| 10 | success, reboot recommended |
| 1 | error (apt, snapshot, disk, lock) |
| 2 | cancelled by user |
| 3 | snapshot unavailable and update aborted |

### Snapshot naming

```
before-update-2027-10-14-1530
before-kernel-6.12.9-2027-11-02
first-run-2027-10-14
```

The name is shown before the update starts. The date is local time; the
machine-readable timestamp is in the Timeshift metadata.

### Configuration

`/etc/otter/current.conf`:

```ini
# Take a Timeshift snapshot before a full update.
SNAPSHOT=yes

# Keep at most this many pre-update snapshots.
SNAPSHOT_KEEP=5

# Update Flatpak apps during `current`? ask|yes|no
FLATPAK=ask

# Reboot prompt: quiet|normal|off
REBOOT_PROMPT=quiet

# Update channel: stable|preview
CHANNEL=stable
```

Per-user overrides live in `~/.config/otter/current.conf`; the system file is
the default. No secrets are stored here.

## Snapshots with Timeshift

### Layout

Timeshift Btrfs mode expects the Timeshift layout:

```
@           /
@home       /home
```

Snapshots are stored at `/timeshift-btrfs/snapshots/` on the top-level Btrfs
volume, outside `@`. This is Timeshift’s location, not a `@snapshots` subvolume.
Do not mount the top-level volume into `/`.

### Policy

| Snapshot | When | Retain |
|----------|------|--------|
| Pre-update | Before every `current` full update | 5 |
| Daily | Once a day when the system is on | 5 |
| Weekly | Once a week | 2 |
| Boot | Before boot? Timeshift “boot” level | 3 |
| First run | After `paw` completes | 1, kept until replaced |
| Manual | `timeshift --create` or GUI | user-managed |

- Home is excluded by default. Users who want home snapshots can enable them;
  explain the space cost.
- Snapshots are local and read-only. They protect against bad updates and
  accidental system changes, not disk failure, theft, or fire.
- Prune old snapshots automatically. Never prune the snapshot that is currently
  being used for a rollback.
- Warn when the filesystem is more than 80% full; stop at 90% for automatic
  snapshots.

### Timeshift configuration

The installer writes a Timeshift configuration with:

- mode: Btrfs
- snapshot device: the root Btrfs volume
- exclude: `/home`, `/var/cache`, `/var/tmp`, `/var/log`? Timeshift’s defaults
  exclude some; keep `/var/log` for diagnosis.
- schedule: daily 5, weekly 2, boot 3
- pre-update snapshots created by `current`, not by a timer
- no automatic restore
- no snapshot of unmounted external disks

The exact JSON schema is validated on the build machine during Phase 2. Do not
guess it in the installer without a VM test.

### `grub-btrfs`

Debian 13 does not package `grub-btrfs`. Otter vendors it as
`grub-btrfs` in the Otter repository.

- Install `/etc/grub.d/41_snapshots-btrfs` and the `grub-btrfsd` service.
- Configure `grub-btrfsd --timeshift-auto` (or the correct snapshot path) so
  new snapshots appear in GRUB without a manual `update-grub`.
- Add a “Snapshots” submenu with the date, comment, and kernel.
- Boot entries mount the snapshot read-only and add `snapshot` to the kernel
  command line.
- Test with: create snapshot, reboot, boot snapshot, confirm read-only, reboot
  normal, delete snapshot, confirm menu updates.
- If `grub-btrfs` fails, the normal GRUB menu and system boot must still work.

### Restore paths

**From a running system:**

```
current --rollback
```

This lists snapshots, asks for confirmation, runs `timeshift --restore`, and
tells the user to reboot. It never restores silently.

**From GRUB:**

1. Choose “Snapshots” → the desired snapshot.
2. Boot read-only. Use it to inspect or copy files.
3. Reboot into the normal system and run `current --rollback`, or restore from
   a live USB.

**From a live USB:**

1. Boot Otter live.
2. Open Timeshift.
3. Select the installed system’s Btrfs volume.
4. Restore the chosen snapshot.
5. Reboot.

**If the system will not boot at all:**

- GRUB recovery mode, previous kernel, or snapshot entry.
- Live USB + Timeshift.
- `otter doctor` from the live session if the installed root is mounted.

### Caveats

- A snapshot restore rewinds the system, not the user’s files (home is
  excluded).
- Flatpak apps installed system-wide live under `/var/lib/flatpak` and are
  included in the root snapshot; per-user Flatpaks in `~/.local/share/flatpak`
  are not.
- Database files in `/var` may be inconsistent if restored while services
  were running. Restoring from a live USB is safest.
- Encryption does not change the snapshot model. Timeshift works on the
  unlocked Btrfs volume.
- Snapshots do not replace backups. `paw` recommends an external backup and
  `otter doctor` reminds the user if no backup tool is configured.

## Kernel updates

- `apt full-upgrade` may install a new kernel.
- Keep the previous two kernels.
- Never remove the running kernel.
- GRUB’s advanced menu lists previous kernels.
- If a new kernel fails to boot, select the previous kernel. Automatic
  boot-count fallback is a 1.1 goal, not a 1.0 promise.
- Firmware and microcode update through apt; `fwupd` handles device firmware
  separately and only when the user asks.

## Flatpak

- Flathub is opt-in in `paw`.
- Flatpak apps update through GNOME Software or `den update`.
- `current` asks whether to include Flatpak updates.
- Runtime updates can be large; show the download size before starting.
- Flatpak apps are sandboxed; do not grant filesystem access by default.
- Removing a Flatpak leaves user data unless the user chooses to remove it.

## Release upgrades

### Versioning

- `MAJOR.MINOR.PATCH`.
- Codename per minor release.
- 1.0.0 is the first stable; 1.0.1, 1.0.2 are point releases.
- 1.1.0 “Oxbow” is the next minor; 2.0.0 “Estuary” is the next major.

### Support window

- Each stable minor gets **3 years of security updates** from its release.
- 1.0 “Riverbend”: October 2027 → October 2030.
- 1.1 “Oxbow”: 2028 → 2031, overlapping.
- 2.0 “Estuary”: 2029 → 2032.
- No forced upgrades. A user can stay on 1.0 for its full window.

### Upgrade path

1. Read the release notes and the upgrade guide.
2. Back up home and important files.
3. Run `current --check` and apply pending updates.
4. Take a manual snapshot named `before-upgrade-1.1`.
5. Change the Otter repository suite from `riverbend` to `oxbow`.
6. Run `current` (or the documented `current --upgrade` once it exists).
7. Reboot.
8. Run `otter doctor` and the post-upgrade checklist.

Do not enable Debian testing or unstable. Do not cross a Debian major release
without a documented 2.0 upgrade guide.

## Notifications and calm

- Security updates do not notify unless a reboot is required.
- `current` prints to the terminal; it does not open a modal dialog.
- A reboot hint appears once in the notification tray, not every hour.
- No “update now or later” popup that steals focus.
- No update count badge on the Whisker menu.
- Failed updates produce one clear notification with the log path and the
  rollback command.

## Testing

| Test | Expected |
|------|----------|
| `current --check` offline | Clear error, no partial state |
| `current` with no updates | “Nothing to do”, no snapshot |
| `current` with a kernel update | Snapshot, install, reboot hint |
| Snapshot fails (disk full) | Update aborts, snapshot error shown |
| Interrupted apt | Next `current` recovers; `dpkg --configure -a` guidance |
| Restore from running system | Reboot prompt, system boots restored |
| Restore from live USB | Root restored, user data intact |
| ext4 install | `current` explains snapshots unavailable, still updates |
| Encrypted install | Snapshot and restore work after unlock |
| Flatpak enabled | Apps update; failures do not block apt |
| `grub-btrfs` missing | Normal boot works; snapshot menu absent |

## Acceptance criteria

- A full update always has a named snapshot, or does not start.
- A failed snapshot stops the update.
- A snapshot can be restored from a running system and from a live USB.
- GRUB lists snapshots and boots them read-only.
- Security updates install without user action.
- No automatic reboot, no forced feature upgrade.
- The user can stay on 1.0 for three years.
- The rollback command is printed after every successful update.
- `otter doctor` reports snapshot health in one line.
