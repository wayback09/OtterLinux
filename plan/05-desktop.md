# 05 · Desktop

## The first five minutes

The installed system boots to a calm LightDM greeter, logs in, and shows:

- The Riverbend wallpaper.
- A top panel with a Whisker menu on the left, workspaces, window buttons, a
  clock, and a small tray.
- No desktop icons.
- No welcome carousel. `paw` opens once, quietly, and can be skipped.
- No update popup, no “rate us”, no account prompt.

The goal is a desktop that looks intentional before the user changes anything.

## Session defaults

| Setting | Default |
|---------|---------|
| Session | Xfce 4.20, X11 |
| Window manager | xfwm4 with compositing |
| Panel | Top, 36 px, full width |
| Menu | Whisker, left |
| Workspaces | 2 (1 row) |
| Desktop icons | Off |
| Dock | Off (optional extension) |
| Window buttons | Close, maximize, minimize on the right |
| Theme | Riverbend (light) |
| Icon theme | Papirus with teal folders |
| Cursor | Bibata Modern Classic, 24 px |
| UI font | Inter 10.5 pt |
| Terminal font | DejaVu Sans Mono 10 pt |
| Wallpaper | Riverbend light |
| Sounds | None |
| Notifications | xfce4-notifyd, one at a time |
| Screen lock | light-locker, on suspend and after 5 minutes |
| Power profile | Balanced |

## Panel layout

```
[ Whisker ] [ Workspaces ] [ Window buttons ........ ] [ Tray ] [ Clock ] [ Show desktop ]
```

- **Whisker menu:** search on open, favourites at the top, categories below.
  Favourites: Firefox, Files, Terminal, Mousepad, Settings.
- **Workspaces:** 2; horizontal; names “One” and “Two” (renameable).
- **Window buttons:** expand, only the current workspace, no urgency flash.
- **Tray:** NetworkManager, volume, power, Bluetooth, clipboard, notifications.
  Hidden by default: nothing. The tray should not be a junk drawer.
- **Clock:** `%H:%M`, date on hover, no seconds, no weather.
- **Show desktop:** small icon at the far right; can be removed.

Dock: not installed. Users who want one can enable `xfce4-panel`’s dock-like
mode or install Plank via `den`.

## Desktop

- No icons by default. Right-click offers “Open terminal here”, “Create
  launcher”, and display settings.
- Wallpaper: one image per theme, no slideshow, no XML animation.
- Desktop menu: minimal; no “install updates” entry.
- Trash: not on the desktop; available in Thunar.

## Window behaviour

- Click to focus; raise on click; no focus-follows-mouse by default.
- Double-click to open files (single-click is a setting).
- Window snap to screen edges; `Super+←/→` tiles left/right.
- Compositing on; no wobbly windows, no cube, no burn effect.
- Shadows: subtle; inactive windows dim slightly in the dark theme.
- Titlebar height: 28 px; buttons 16 px; no titlebar gradient.
- Alt+Tab: window switcher with icons; no live previews in 1.0.

## Keyboard shortcuts

| Shortcut | Action |
|----------|--------|
| `Super` | Open Whisker menu |
| `Super+T` | Terminal |
| `Super+E` | File manager |
| `Super+L` | Lock screen |
| `Super+←/→` | Tile window left/right |
| `Super+↑` | Maximize |
| `Super+↓` | Restore/minimize |
| `Print` | Screenshot (region dialog) |
| `Ctrl+Alt+T` | Terminal (secondary, familiar) |
| `Ctrl+Alt+Delete` | Lock screen, not reboot |
| `Alt+F2` | Application finder |
| `Alt+F4` | Close window |
| `Super+D` | Show desktop |
| `Super+1/2` | Workspace 1/2 |

Shortcuts are visible in Settings → Keyboard → Application Shortcuts. No
hidden chords.

## App set

### Default

| Job | App | Package | Notes |
|-----|-----|---------|-------|
| Web | Firefox ESR | `firefox-esr` | Debian’s long-support build |
| Mail | Thunderbird | `thunderbird` | Local-first, no account required |
| Office | LibreOffice Writer, Calc, Impress | `libreoffice-writer`, `-calc`, `-impress` | Full suite for familiarity |
| Video | Celluloid | `celluloid` | mpv backend, simple UI |
| Music | Rhythmbox | `rhythmbox` | Local library first |
| Images | GIMP | `gimp` | Full editor |
| Image viewer | Ristretto | `ristretto` | Fast, Xfce-native |
| PDF | Evince | `evince` | Fast and accessible |
| Text | Mousepad | `mousepad` | Plain and quick |
| Calculator | Galculator | `galculator` | Small |
| Archives | File Roller | `file-roller` | With `zip`, `unzip`, `p7zip-full` |
| Screenshots | Xfce4 Screenshooter | `xfce4-screenshooter` | Bound to `Print` |
| Disks | GNOME Disks | `gnome-disk-utility` | Partitions, SMART basics |
| Backups | Timeshift | `timeshift` | System snapshots, not home backup |
| Apps | GNOME Software + Flatpak | `gnome-software`, `flatpak` | Flathub opt-in |
| Passwords | none | — | KeePassXC recommended via `paw`/`den` |
| Firmware | fwupd | `fwupd` | Manual checks |
| Scanner | Simple Scan | `simple-scan` | Driverless |
| Task manager | Xfce4 Taskmanager | `xfce4-taskmanager` | Ctrl+Shift+Esc |

### Optional, one command away

`keepassxc`, `inkscape`, `audacity`, `transmission-gtk`, `mpv`, `git`, `htop`,
`neofetch` (fun, not default), `steam` (Flatpak or Debian), `virt-manager`,
`libreoffice-base`, `thunderbird` add-ons.

Do not preinstall a second app for a job the default already does. Do not
install games, extra themes, cloud clients, or vendor daemons.

### Why these apps

- Firefox ESR and Thunderbird are the Debian long-support choices; no Snap.
- LibreOffice is the only office suite most people recognise. Writer, Calc,
  and Impress cover the common jobs; Base and Math are optional.
- Celluloid is a thin mpv front end; no library or account.
- Rhythmbox is local-first; no streaming service integration.
- GIMP is heavier than a viewer, but it is the one image editor people expect.
  Ristretto handles quick viewing.
- Evince is accessible and fast. No browser-based PDF viewer by default.
- GNOME Software is familiar and supports Flatpak; a custom store is not worth
  the maintenance.

## Application defaults

### Firefox ESR

- Homepage: local `file:///usr/share/otter/start.html` (no network on launch).
- Search: DuckDuckGo; no sponsored suggestions.
- Telemetry, studies, crash reporting, and “recommended content” disabled via
  `policies.json`.
- No Pocket, no Firefox account prompt, no default browser check.
- Downloads: `~/Downloads`.
- PDFs: open in Evince by default.
- Hardware video decoding enabled where the driver supports it.
- Extensions: none preinstalled. uBlock Origin is recommended in `paw`, not
  forced.

### Thunderbird

- Local folders first; no account setup wizard on first launch.
- Telemetry and crash reporting off.
- Default send format: plain text and HTML alternative.
- No RSS feeds, no chat, no calendar by default (available in the app).
- OpenPGP available but not configured.

### LibreOffice

- UI: standard toolbar, not notebookbar.
- Default format: ODF; keep Microsoft formats as “Word/Excel/PowerPoint”.
- Autosave every 10 minutes; no cloud.
- Fonts: Liberation and Noto installed for document compatibility.
- No first-run donation popup? The upstream popup can appear; suppress it with
  a configuration if possible.

### Terminal

- Profile “Otter”: DejaVu Sans Mono 10, 10,000 lines scrollback, no
  transparency, block cursor, no bell.
- Colors match the Riverbend palette; solarized-like contrast, not neon.
- Shell: bash with a short prompt (`user@otter:~$`), no ASCII art on every
  shell.
- `ls` aliases are not forced; keep Debian defaults.

### Thunar

- List view; show hidden files off; thumbnails for local images only.
- Single-click off; “Delete” asks for confirmation; “Move to trash” default.
- No bulk rename plugin by default; available via `den`.
- Mount removable media automatically; no auto-run.

## First run: `paw`

`paw` opens once after the first login. It is a small wizard, not a carousel.

Steps:

1. **Welcome.** One sentence, theme choice (light/dusk), “Skip for now”.
2. **Network.** If offline, show Wi-Fi networks; allow skip.
3. **Apps.** Offer Flathub (off by default) and a short list of optional apps
   (KeePassXC, VLC/mpv, GIMP if not installed, Steam). All unchecked.
4. **Snapshot.** Explain that Otter will take a first snapshot now; show
   progress; allow skip with a warning.
5. **Done.** “Type `otter` any time.” No newsletter, no account.

`paw --skip` marks it done. `paw --reset` runs it again. The marker is
`~/.config/otter/paw-done`. It is idempotent and safe to rerun.

## Settings defaults

| Area | Default |
|------|---------|
| Display | Mirror on first connect; extend when a second display is detected? Ask once |
| Scaling | 1.0; 1.25 offered in Settings |
| Night light | Off (Xfce has no built-in; redshift optional) |
| Audio | PipeWire; volume 50%; no startup sound |
| Microphone | Unmuted, but apps must request access; no always-on assistant |
| Bluetooth | Service on; adapter off until toggled |
| Wi-Fi | On; MAC randomisation on |
| Power | Balanced; lid suspend; screen blank 5 min; suspend 20 min on battery |
| Lock | On suspend and after 5 min; password required |
| Updates | Security automatic; feature updates manual via `current` |
| Notifications | One at a time; no sound; do not disturb toggle in tray |
| Printer | Discovered automatically; no remote admin |
| Time | Network time on; 24-hour clock follows locale |

## Accessibility

- **Orca** installed and launchable from the menu; not autostarted. It must
  work in the live session and the installer.
- **High contrast** theme included and selectable in Appearance.
- **Large text** toggle in Appearance; 125% scaling supported.
- **Keyboard-only:** every installer screen, first-run screen, and settings
  dialog is reachable without a mouse. Focus is always visible.
- **Focus rings:** river teal, 2 px, 2 px offset, visible in both themes.
- **Reduced motion:** respected by the panel, notifications, and website.
- **Captions:** not applicable by default; video apps handle their own.
- **Screen reader test:** install, first boot, open Whisker, launch Firefox,
  read a PDF, shut down.
- **Colour:** never use colour alone to convey state; pair with text or icon.
- **Contrast:** WCAG AA for text and controls in both themes.

## Localisation

- English (US) is the source language and the default live locale.
- At least German, French, Spanish, and Portuguese (Brazil) are tested for 1.0;
  more are welcome via Weblate.
- Locale packages for Firefox, Thunderbird, LibreOffice, and the desktop are
  installed for the chosen language when available.
- Noto fonts cover common scripts. Missing glyphs are bugs.
- Right-to-left layouts are a 1.1 test target, not a 1.0 claim.
- Dates, numbers, and currency follow the locale; the clock is 24-hour where
  the locale expects it.

## How the defaults are delivered

- System-wide Xfce config: `/etc/xdg/xfce4/` and `/etc/xdg/xfce4-panel/`.
- New-user skeleton: `/etc/skel/.config/xfce4/` with the panel, keyboard
  shortcuts, and Thunar settings.
- `xfconf` XML is generated once on the build machine and committed as plain
  files. Do not run a “first boot configurator” that rewrites the user’s
  choices.
- Theme packages install to `/usr/share/themes/`, `/usr/share/icons/`, and
  `/usr/share/backgrounds/otter/`.
- LightDM config: `/etc/lightdm/lightdm.conf.d/50-otter.conf` and
  `/etc/lightdm/lightdm-gtk-greeter.conf.d/50-otter.conf`.
- Autostart: `/etc/xdg/autostart/otter-paw.desktop`, with
  `X-GNOME-Autostart-enabled=true` and a marker check inside `paw`.
- No system-wide aliases that surprise the user. No custom `bashrc` beyond a
  short prompt and `alias ll='ls -l'` if the user opts in.

## What is not on the desktop

- No Conky, docks, widgets, or desktop clocks.
- No weather, news, stocks, or “inspiration” panel plugins.
- No telemetry or crash reporter.
- No cloud sync icons.
- No game launchers.
- No “welcome to Otter” web page that opens on every login.
- No root terminal launcher in the menu. `sudo` in a normal terminal is enough.
- No Wine, VirtualBox, or proprietary drivers by default.

## Acceptance criteria

- A new user can find the browser, files, terminal, settings, and shutdown in
  under 10 seconds.
- The panel fits at 1024×768 without hiding the clock or tray.
- Light and dusk themes are complete; no white flashes or unreadable menus.
- The app set opens, and each default app has a sensible file association.
- `paw` completes and can be skipped; it never opens twice.
- Orca starts, reads the Whisker menu, and can launch Firefox.
- 125% scaling works on a 1920×1080 display; 150% is documented as
  best-effort.
- No default app phones home on launch beyond its normal update check.
- Idle RAM is ≤ 650 MB after 5 minutes.
