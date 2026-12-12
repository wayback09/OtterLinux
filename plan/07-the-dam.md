# 07 · The Dam — CLI specifications

The Dam is five small tools installed by default. They are wrappers over
standard Debian mechanisms, not a new package manager, init system, or daemon
fleet.

## Shared rules

- **Language:** Python 3.11+ standard library only, except where a GTK dialog
  is needed (`python3-gi`). No compiled services. No third-party Python
  packages.
- **Packaging:** one source package, `otter-tools`, installing:
  - `/usr/bin/otter`, `den`, `current`, `paw`, `riffle`
  - `/usr/lib/otter/otterlib.py`
  - `/usr/share/man/man1/*.1`
  - `/usr/share/bash-completion/completions/*`
  - `/etc/otter/*.conf`
  - `/usr/lib/systemd/user/otter-*.service` only if needed (avoid in 1.0)
- **Help:** every command supports `--help` and has a man page.
- **Version:** `--version` prints `otter-tools X.Y.Z`.
- **Config:** plain text under `/etc/otter/` (system) and `~/.config/otter/`
  (user). No binary config, no database.
- **State:** `/var/lib/otter/` and `~/.local/state/otter/`.
- **Logs:** stderr for humans, journald for system actions. No log upload.
- **Locale:** gettext; English source. Translations ship when they are ready.
- **Network:** only apt, Flatpak, and fwupd. No analytics, no version pings, no
  “check for news”.
- **Privilege:** ask through `sudo`/`pkexec`; never run the whole tool as root
  unless the operation requires it. Never store a password.
- **Safety:** destructive actions show the target and require confirmation.
  `--yes` exists for scripts, and is never the default.
- **Exit codes:**

| Code | Meaning |
|------|---------|
| 0 | success |
| 1 | runtime error |
| 2 | usage error |
| 3 | cancelled by the user |
| 4 | prerequisite missing (tool, filesystem, network) |
| 10 | success, reboot recommended |

### Shared library

`otterlib.py` provides:

- `run(cmd, check=True, capture=False)` with a consistent error message.
- `have(cmd)`, `is_root()`, `sudo(cmd)`.
- `confirm(question, default=False)`; respects `--yes`.
- `apt_lock_busy()`.
- `read_config(path, defaults)` and `write_config()`.
- `notify(summary, body)` via `notify-send` if available.
- `human_size()`, `human_time()`.
- `fail(message, code=1)` and `warn()`.

Do not duplicate these in each tool.

## `otter` — say hello

```
otter [summary]
otter doctor [--verbose]
otter logs [--boot] [--lines N]
otter about
otter --version
```

### `otter` (summary)

Shows a short, friendly system summary. No network. Example:

```
      ___
     /o o\    Otter Linux 1.0.2 “Riverbend”
    (  ^  )   Xfce 4.20 · Linux 6.12.34-amd64 · x86_64
     \___/    up 3 days, 4 hours · 1.2 GB / 7.7 GB
              Debian 13 · 1,842 packages · 6 Flatpaks
              snapshots: 4 · updates: 3 security, 2 feature
```

- Memory uses `free -m`; packages use `dpkg-query`; Flatpaks use
  `flatpak list --app`.
- “updates” uses the last cached apt lists; if absent, omit the line rather
  than hitting the network.
- If `--json` is added in 1.1, keep the human output unchanged.

### `otter doctor`

Checks, in order:

| Check | Healthy | Warning/failure |
|-------|---------|-----------------|
| Bootloader | GRUB config exists | “No GRUB config; reinstall the bootloader” |
| Secure Boot | Off | “On: Otter 1.0 does not support Secure Boot” |
| Snapshots | Btrfs + Timeshift responds | “Not Btrfs / Timeshift unavailable” |
| Disk | < 80% used | 80–90% warn, > 90% fail |
| Failed units | none | list the unit names |
| Firmware | fwupd available, no updates | updates available |
| AppArmor | enabled, profiles loaded | disabled |
| Firewall | nftables ruleset loaded | inactive |
| Time sync | synchronized | not synchronized |
| Reboot | not required | “reboot recommended” |
| Kernel | running matches installed | mismatch |

- `--verbose` shows the command output.
- Exit 0 if all checks pass or only informational; 1 if any warning; 2 if any
  failure. The human summary always ends with one suggestion, not a wall of
  red.
- Never changes anything. `otter doctor --fix` is not a 1.0 feature.

### `otter logs`

- Default: `journalctl -b -p err` tail 60 lines, plus any Otter tool errors.
- `--boot N`: previous boot.
- `--lines N`: override.
- Redact nothing automatically; tell the user to review before sharing.
- No upload.

### `otter about`

Version, licence, source URL, credits, “independent, not affiliated with
Debian”, and the mascot name. One screen.

## `den` — install things

```
den search <term>
den info <package>
den add <package> [--apt|--flatpak] [--yes]
den remove <package> [--apt|--flatpak] [--yes]
den list [--apt|--flatpak]
den update [--yes]
den why <package>
```

### Behaviour

- **Search** queries apt and Flathub (if configured) and labels each result.
  Show at most 20 per source, with a “refine your search” hint.
- **Add** prefers a native Debian package. If none exists, it tries Flathub
  and says so before installing. The user can force a source.
- **Remove** checks reverse dependencies. If removing a package would remove a
  core component, refuse and explain. If it would remove a meta package,
  confirm with the list.
- **List** shows manually installed apt packages and installed Flatpaks.
- **Update** refreshes apt lists and updates Flatpak apps. It does **not**
  upgrade the system; that is `current`’s job.
- **Why** shows why a package is installed (reverse dependencies, manual flag).

### Output example

```
$ den search notes
debian
  xfce4-notes-plugin   Notes plugin for the Xfce4 panel
  cherrytree           hierarchical note taking application
flathub
  org.keepassxc.KeePassXC   KeePassXC password manager
  md.obsidian.Obsidian      Obsidian note-taking app

$ den add keepassxc
  source   debian
  package  keepassxc 2.7.9-1
  size     12.4 MB download, 48.1 MB installed
  install? [Y/n] y
  ...
  done. Find it in the menu under “Accessories”.
```

### Rules

- Never add a third-party apt repository. Flathub is the only extra source,
  and only with consent.
- Never install Snap.
- Never run a remote script.
- If the apt lock is held, say which process and suggest waiting; do not kill
  it.
- If the package is already installed, say so and offer `den update`.
- If a Flatpak app ID is given with `--apt`, explain the mismatch.
- Keep a log of actions in journald. Do not write a separate history file.

## `current` — safe updates

See [`06-updates.md`](06-updates.md) for policy. CLI:

```
current [--check] [--yes] [--no-snapshot]
current [--snapshots]
current [--rollback [ID]]
current --snapshot-only [--comment TEXT]
current [--channel stable|preview]
```

### Preflight

1. Confirm the root filesystem and snapshot capability.
2. Check the apt lock; stop with a clear message if busy.
3. Check disk space: at least 2 GB free plus an estimate.
4. Check network reachability only when needed; offline gives a clear error.
5. Read `/etc/otter/current.conf`.

### `--check`

- `apt update` (needs root), then list upgradable packages grouped as
  security, kernel, features, and other.
- Flatpak: list available updates if Flatpak is configured.
- Does not create a snapshot.
- Exit 0 even if updates are available; the text says what is waiting.

### Default update

1. Show the grouped list and the snapshot name.
2. Confirm.
3. Create the snapshot. Abort if it fails.
4. Run `apt-get -y full-upgrade` with conservative config-file handling.
5. Update Flatpak apps if enabled and confirmed.
6. Detect `/var/run/reboot-required`.
7. Print the result, the snapshot name, and the rollback command.
8. Exit 10 if a reboot is recommended.

### `--snapshots`

Parse `timeshift --list` into a table:

```
ID  DATE                 NAME                            SIZE
0   2027-10-14 15:30     before-update-2027-10-14-1530   1.2 GB
1   2027-10-13 09:00     daily-2027-10-13                1.1 GB
```

If Timeshift is unavailable, say why.

### `--rollback`

- List snapshots and prompt for an ID.
- Show exactly what will be restored (`@`, not `/home`).
- Require typed `RESTORE`.
- Run Timeshift’s restore command; validate the exact flags on the build
  machine.
- Tell the user to reboot.
- Refuse from a live session unless the installed root is explicitly mounted;
  point to the Timeshift GUI instead.

### `--snapshot-only`

Used by `paw` and by users who want a restore point before manual work:

```
current --snapshot-only --comment "before upgrade"
```

Creates a Timeshift snapshot and prints its name. No apt operations.

### `--no-snapshot`

Prints a warning, requires an explicit `--yes` in non-interactive use, and
records the decision in the journal. Never the default.

### Failure handling

| Failure | Action |
|---------|--------|
| Snapshot fails | Stop; suggest freeing space or `--no-snapshot` |
| apt fails | Stop; show the failing package and suggest `dpkg --configure -a` |
| Disk fills | Stop; do not delete snapshots automatically |
| Flatpak fails | Report; apt update remains successful |
| Interrupted | Next run detects the dpkg state and explains |

## `paw` — first splash

```
paw [--skip] [--reset] [--cli] [--yes]
```

Runs once after the first login. A GTK3 wizard with a CLI fallback.

### Steps

1. **Welcome.** Otter mark, one sentence, theme choice (light/dusk), “Skip”.
2. **Network.** Show Wi-Fi if offline; allow skip.
3. **Optional apps.** Flathub toggle (off), KeePassXC, VLC/mpv, Steam. All
   unchecked. Explain each in one line.
4. **First snapshot.** Explain what a snapshot is and is not. Create it with
   `current --snapshot-only --comment first-run`. Allow skip with a warning.
5. **Done.** “Type `otter` any time.” Close.

### Markers and idempotence

- `~/.config/otter/paw-done` marks completion.
- `--skip` creates the marker and exits 0.
- `--reset` removes the marker and runs again.
- The autostart entry checks the marker and exits immediately if present.
- Running `paw` manually always works, even after completion.

### Rules

- Never require an account.
- Never enable Flathub without consent.
- Never install optional apps silently.
- If a step fails, allow the user to continue; the wizard is not a gate.
- No telemetry, no “help us improve” checkbox.

## `riffle` — change the mood

```
riffle [status]
riffle light
riffle dusk
riffle accent <teal|clay|river|leaf>
```

### What it changes

| Surface | Mechanism |
|---------|-----------|
| GTK theme | `xfconf-query -c xsettings -p /Net/ThemeName` |
| Icon theme | `/Net/IconThemeName` |
| Cursor | `/Gtk/CursorThemeName` |
| Window manager | `xfconf-query -c xfwm4 -p /general/theme` |
| Desktop wallpaper | all `last-image` properties in `xfce4-desktop` |
| Terminal colors | `~/.config/xfce4/terminal/terminalrc` |
| Qt palette | `qt5ct`/`qt6ct` config + `QT_QPA_PLATFORMTHEME` |
| LightDM greeter | system helper with `pkexec` |
| GRUB background | system helper with `pkexec` |
| Otter tools | `~/.config/otter/theme.conf` for future tools |

### Behaviour

- `riffle` with no argument prints the current theme, accent, and wallpaper.
- `riffle light` and `riffle dusk` are idempotent.
- `riffle accent clay` changes the accent while keeping the current
  light/dusk mode. Accent variants: teal (default), clay, river, leaf.
- Wallpaper changes for every connected monitor.
- Some apps keep old colors until restart. `riffle` names the common ones
  (Firefox, LibreOffice, Thunar) and does not kill them.
- System-wide surfaces (greeter, GRUB) require authentication. If the user
  cancels, the user-level theme still applies and the tool says so.
- `riffle auto` is a 1.1 feature; in 1.0 it prints “not yet” and exits 4.
- No theme daemon, no scheduled switching, no animated wallpapers.

### Theme names

- GTK: `Riverbend`, `Riverbend-Dusk`, `Riverbend-Clay`, etc.
- xfwm4: matching names.
- Icons: `Papirus`, `Papirus-Dark`.
- Cursor: `Bibata-Modern-Classic`.
- Wallpaper: `/usr/share/backgrounds/otter/riverbend.svg` and
  `riverbend-dusk.svg`.

### Failure handling

- If `xfconf-query` is missing, explain that the Xfce session is not running.
- If a theme is missing, fall back to the current theme and report the missing
  package.
- If GRUB update fails, keep the user theme and print the GRUB error.
- Do not edit `~/.config` files that belong to another tool without a backup.

## Man pages

Each tool gets a section-1 man page with:

- NAME, SYNOPSIS, DESCRIPTION
- OPTIONS
- EXAMPLES
- FILES
- EXIT STATUS
- SEE ALSO (`otter(1)`, `den(1)`, `current(1)`, `paw(1)`, `riffle(1)`,
  `timeshift(1)`, `apt(8)`)
- BUGS (issue tracker URL)

Keep the man pages short. The website docs carry the long explanations.

## Tests

### Unit tests

- Config parsing and defaults.
- Confirmation and `--yes` behavior.
- Exit codes.
- Human-size formatting.
- Command construction (mock `run`).

### Integration tests

Run in a disposable VM or container with a fake apt/Timeshift:

- `otter doctor` on a healthy and a broken system.
- `den search` offline and online.
- `den add` with an apt package, a Flatpak, and a missing package.
- `current --check` with no updates and with updates.
- `current` with a failing snapshot (must abort).
- `current --rollback` cancellation.
- `paw --skip`, `--reset`, and a full CLI run.
- `riffle light`, `dusk`, `accent clay`; verify xfconf values.

### Manual tests

- Non-English locale.
- Terminal without color.
- Read-only home.
- No network.
- Apt lock held.
- Running as root and as a normal user.
- 80-column terminal and a narrow 60-column terminal.

## Packaging

- `otter-tools` depends on `python3`, `python3-gi` (for `paw`), `timeshift`,
  `flatpak` (optional but recommended), `xfconf`, `zenity` (fallback),
  `policykit-1`/`polkitd`.
- `Recommends: gnome-software-plugin-flatpak, fwupd`.
- No `Suggests` that install a browser or an office suite.
- The package is signed in the Otter repository.
- Version the tools with the distro (`1.0.x`) but keep a separate internal
  version for bug reports.

## What The Dam will never do

- Send telemetry or a “hello” ping.
- Install software without showing what and from where.
- Add a third-party apt repository.
- Modify the bootloader without authentication.
- Restore a snapshot without a typed confirmation.
- Remove a package without listing what depends on it.
- Pretend a failed operation succeeded.
- Require an account, a cloud service, or an internet connection for basic
  help.
