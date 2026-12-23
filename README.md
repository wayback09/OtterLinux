<p align="center">
  <img src="site/assets/otter-mark.svg" alt="Otter Linux" width="96" />
</p>

# Otter Linux

> A small, calm Linux that grows on you.

Otter is a planned desktop distribution built on Debian 13 stable, with a lean
Xfce desktop, Btrfs snapshots, and a small set of friendly tools called
**The Dam**. It is currently **pre-alpha**: the plan and the build scaffold are
public, but there is no downloadable ISO yet.

The project lives in three pieces:

- **`PLAN.md`** — the full distribution plan: vision, technical foundation,
  software, release engineering, QA, risks, and open decisions.
- **`site/`** — the public website, deployed via GitHub Pages at
  <https://wayback09.github.io/OtterLinux/>.
- **`distro/`** — a deliberately small Debian `live-build` scaffold that can
  produce a bootable live image for testing.

## Status

| Piece | State |
|-------|-------|
| Plan & brand | Done (v0.1) |
| Website | Built; deployable |
| Live ISO scaffold | Boots in progress; not yet tested on this machine |
| Installer (Calamares) | Not wired |
| Boot-menu snapshot restore | Blocked on vendoring `grub-btrfs` |
| 1.0 “Riverbend” | Target: October 2027 |

## Website

The site is generated from `src/` so the nav, footer, and metadata stay
consistent. **Do not edit `site/*.html` by hand** — edit the page body in
`src/pages/` (or `src/shell.html`), then rebuild:

```sh
python3 tools/build_site.py
```

Preview locally:

```sh
python3 -m http.server 8080 --directory site
# visit http://localhost:8080
```

The site is plain HTML, CSS, and JavaScript. No build dependencies, no
trackers, no external fonts — Inter and Fraunces are self-hosted in
`site/assets/fonts/`.

### Deploying

The live site is hosted on **GitHub Pages** at
<https://wayback09.github.io/OtterLinux/> and deployed automatically from `site/`
by [`.github/workflows/pages.yml`](.github/workflows/pages.yml) on every push to
`main`.

In the GitHub repository settings, make sure **Settings → Pages → Build and
deployment → Source** is set to **GitHub Actions**.

`python3 tools/build_site.py` copies `PLAN.md` into `site/` so the “Download the
plan” link works.

## Distro scaffold

On a Debian 13 machine:

```sh
sudo apt install live-build debootstrap squashfs-tools xorriso \
  isolinux syslinux-common syslinux-efi grub-pc-bin grub-efi-amd64-bin \
  mtools dosfstools qemu-system-x86 \
  build-essential debhelper dh-python

sudo ./distro/scripts/build-iso.sh
sudo ./distro/scripts/test-qemu.sh
```

Read `distro/README.md` for what works and what is still a stub. The first
milestone is a live session that boots to Xfce with the Riverbend wallpaper and
a working `otter` command.

## Repository layout

```
otterlinux/
├── PLAN.md                  # the distro plan
├── README.md
├── LICENSE
├── src/                     # website source
│   ├── shell.html
│   └── pages/*.html
├── tools/build_site.py      # renders src/ → site/
├── site/                    # built site + assets
├── distro/                  # Debian live-build scaffold
│   ├── live-build/
│   └── scripts/
└── docs/                    # longer docs, as they appear
```

## Licence

Distribution code and The Dam: GPL-3.0-or-later. Website: MIT. Brand and
original artwork: CC BY-SA 4.0. Otter Linux is independent and not affiliated
with Debian.
