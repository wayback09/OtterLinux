# 02 · Identity and design

## The feeling

Warm paper, river teal, soft clay, and a lot of quiet space. Otter should feel
like a well-made notebook, not a gaming rig or a corporate dashboard. The
mascot is friendly, the type is confident, and nothing shouts.

The visual system is already implemented on the website. This document turns
it into a desktop theme specification.

## Name and marks

- **Product name:** Otter Linux. Short form: Otter.
- **Mascot:** Rill, an otter holding a laptop. Rill is a mascot, not a
  spokesperson. Use sparingly.
- **Tagline:** “A small, calm Linux that grows on you.”
- **Release names:** places water goes — Pebble, Brook, Rapids, Riverbend,
  Oxbow, Estuary.
- **Domain:** `otterlinux.org` (planned). Current site:
  `https://wayback09.github.io/OtterLinux/`.

### Logo system

| Mark | Use | Minimum size |
|------|-----|--------------|
| Otter face in a teal circle | App icon, favicon, avatar | 16 px |
| Otter face + `otterlinux` wordmark | Website header, docs, installer | 120 px wide |
| Rill full illustration | About page, wallpaper, welcome | 280 px wide |
| Wordmark only | Footers, legal, terminal banner | 96 px wide |

Rules:

- Clear space around the mark: at least the width of one ear.
- Do not stretch, rotate, recolor, add gradients, or place the face on a busy
  photo.
- The face may be cream-on-teal or teal-on-cream. Never clay-on-clay.
- The wordmark is lowercase `otterlinux`, set in Inter SemiBold with tight
  tracking. The display face is for headlines, not the wordmark.
- Rill may be shown with a laptop, a leaf, or a river stone. Rill does not wear
  clothes, carry weapons, or make brand endorsements.

## Palette

The website tokens are the source of truth. The desktop theme uses the same
values.

### Light — Riverbend

| Token | Hex | Use |
|-------|-----|-----|
| cream | `#f4efe4` | Window background, page |
| paper | `#fbf8f1` | Cards, panels, menus |
| paper-2 | `#ece4d5` | Secondary surfaces |
| ink | `#1b2726` | Primary text |
| ink-soft | `#4b5b58` | Secondary text |
| ink-faint | `#6f7e7a` | Metadata, disabled |
| teal | `#0f5c58` | Accent, links, selected |
| teal-deep | `#0a403d` | Hover, depth |
| teal-soft | `#dbe9e3` | Subtle fills |
| river | `#2f7f8f` | Secondary accent |
| clay | `#b96643` | Warnings, warmth |
| leaf | `#527f54` | Success |
| mint | `#8fe3c9` | Highlights on dark |

### Dark — Dusk

| Token | Hex | Use |
|-------|-----|-----|
| cream | `#0d1413` | Window background |
| paper | `#131c1a` | Cards, panels |
| paper-2 | `#1a2523` | Secondary surfaces |
| ink | `#e9efe6` | Primary text |
| ink-soft | `#a9bab5` | Secondary text |
| ink-faint | `#7e918c` | Metadata |
| teal | `#8fe3c9` | Accent, links |
| teal-deep | `#0b3a37` | Depth |
| teal-soft | `#17322e` | Subtle fills |
| river | `#7fd0dc` | Secondary accent |
| clay | `#f0a987` | Warnings |
| leaf | `#9ac59b` | Success |

### Contrast rules

- Body text must meet WCAG AA (4.5:1). `ink` and `ink-soft` on `cream` and
  `paper` do.
- `clay` is an accent, not body text. Use it for icons, borders, and large
  labels only.
- `mint` on `teal-deep` is for terminal and dark-mode highlights.
- Never use pure black (`#000`) or pure white (`#fff`). The palette is warm.
- Focus rings use `river` at 2 px with a 2 px offset, visible on both themes.

## Typography

| Role | Family | Size / weight |
|------|--------|---------------|
| Display / hero | Fraunces | 44–72 px, 500–600, italic for emphasis |
| Section heading | Fraunces | 26–34 px, 600 |
| UI body | Inter | 10.5 pt, 400 |
| UI strong | Inter | 10.5 pt, 600 |
| Small / metadata | Inter | 9 pt, 400–500 |
| Terminal | DejaVu Sans Mono | 10 pt |
| Installer display | Fraunces | 28–40 px |
| Installer body | Inter | 10.5 pt |

Rules:

- Headlines may use Fraunces italic for one phrase. Do not italicise whole
  paragraphs.
- Body copy is Inter. Do not use Fraunces for buttons or labels.
- Monospace is for commands, paths, versions, and terminal output only.
- Line height: 1.65 for body, 1.15 for display, 1.5 for UI controls.
- Letter spacing: `-0.02em` on display, `0` on body, `0.08em` on small caps.

Both families are self-hosted on the website and will be packaged for the
desktop (`fonts-inter`, `fonts-fraunces` if available; otherwise vendor the
OFL files). Noto Sans/Serif covers missing scripts.

## Layout and shape

- Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64 px.
- Radii: 10 px controls, 12 px small cards, 18 px cards/dialogs, 999 px pills.
- Borders: 1 px `--line`; 2 px for focus and selected states.
- Shadows: soft, low-contrast, never neon.
- The river motif: a single curved line, layered water bands, or a low sun.
  Do not wallpaper every surface with waves.
- Illustration style: flat, warm, limited palette, generous curves, subtle
  grain. No 3D renders, no gradients with plastic shine.

## Motion

- Standard duration: 160–220 ms. Maximum 250 ms.
- Easing: `cubic-bezier(0.2, 0.7, 0.3, 1)`.
- All motion respects `prefers-reduced-motion`.
- No bouncing, parallax, or animated wallpaper in 1.0.
- Window animations are short and subtle; users can disable them in Xfce.

## Voice

Plain, specific, quietly playful. Say what a thing does, not how revolutionary
it is.

| Instead of | Write |
|------------|-------|
| “Next-generation resilience” | “Safe updates with a way back” |
| “Seamless ecosystem integration” | “Your printer works” |
| “Unleash your workflow” | “Open the menu. Pick an app.” |
| “Oops! Something went wrong!” | “The update did not finish. Your last snapshot is safe.” |

River metaphors are seasoning. One per page is plenty. Never make the user feel
stupid.

## Desktop theme deliverables

The theme is a package, not a pile of files in `/etc/skel`.

| Deliverable | Package | Notes |
|-------------|---------|-------|
| GTK3 theme, light + dark | `otter-gtk-theme` | Fork Greybird or Matcha; rebuild with Otter palette |
| xfwm4 window theme | `otter-gtk-theme` | Titlebar, buttons, borders |
| Qt palette | `otter-qt-theme` | `qt5ct`/`qt6ct` config, Fusion style |
| Icon theme | `otter-icon-theme` | Papirus base + teal folder color |
| Cursor theme | `otter-cursor-theme` | Bibata Modern Classic, if licence verified; else Adwaita |
| Wallpapers | `otter-wallpapers` | Riverbend light/dusk, 4K PNG + SVG source |
| LightDM greeter | `otter-greeter` | GTK greeter config + background |
| GRUB theme | `otter-grub-theme` | `theme.txt`, background, PF2 fonts |
| Plymouth theme | `otter-plymouth-theme` | Simple mark + ripple |
| Calamares branding | `otter-installer-branding` | QML, logo, colors, copy |
| Sounds | none in 1.0 | Optional soft login chime in 1.1 |
| Start page | `otter-start-page` | Local HTML, no tracking |

### Technical approach

- **GTK3:** start from a GPL-3.0-compatible upstream theme (Greybird is the
  Xfce default; Matcha is a modern alternative). Rebuild with SCSS variables
  for the palette and a small patch set. Do not ship a fragile pile of
  `gtk.css` overrides.
- **xfwm4:** build from scratch. It is a small set of PNG/SVG assets and a
  `themerc` file; this is where the theme can feel most like Otter.
- **Qt:** use `qt6ct` with the Fusion style and an Otter color palette. Avoid
  Kvantum in 1.0; it adds a dependency and a second theme engine.
- **Icons:** Papirus is complete and familiar. Use `papirus-folder-colors` to
  generate teal folders. Keep the rest of Papirus untouched so app icons stay
  recognisable.
- **LightDM:** `lightdm-gtk-greeter` with a custom background, Inter, and a
  minimal panel. No webkit greeter (not packaged in Debian 13).
- **GRUB:** dark teal background, cream text, river line, snapshot submenu.
  Generate PF2 fonts with `grub-mkfont`. Test at 1024×768 and 1920×1080.
- **Plymouth:** script theme with the otter mark and two slow ripples. It must
  not hide boot errors: `Esc` still shows the log.
- **Calamares:** QML slideshow is optional in 1.0; branding is mandatory.

### Theme acceptance criteria

- Light and dark switch without broken widgets in Xfce Settings, Thunar,
  Mousepad, Xfce Terminal, GNOME Software, and LibreOffice.
- Menus, tooltips, disabled states, selection, and focus rings are legible in
  both themes.
- The greeter, installer, GRUB, and Plymouth use the same palette and mark.
- 100% and 125% scaling are tested; 150% is documented as best-effort.
- No theme asset is loaded from the network.
- Every asset has a source file and a licence note.

## Wallpaper

**Riverbend** — layered teal water, a low warm sun, soft grain, no text.

- Light: cream sky, teal river, clay sun.
- Dusk: deep teal sky, mint highlights, dim clay sun.
- Master: 3840×2160 SVG, exported to PNG at 3840×2160 and 1920×1080.
- Composition keeps the lower third calm for panel and icons; the sun sits
  off-centre, never behind a dialog.
- One wallpaper per theme. No slideshow in 1.0.

## Asset inventory

| Asset | Location | Status |
|-------|----------|--------|
| Otter face SVG | `site/assets/otter-mark.svg` | done |
| Favicon SVG/ICO/PNG | `site/assets/favicon.*` | done |
| Rill light/dark PNG | `site/assets/otter-light.png`, `otter-dark.png` | done |
| Riverbend wallpaper SVG | `site/assets/wallpaper-riverbend.svg` | done; needs dusk variant and 4K export |
| Social card | `site/assets/og.png` | done |
| Web fonts | `site/assets/fonts/` | done |
| GTK/xfwm4 theme | not built | Phase 0–1 |
| Icon/cursor theme | not built | Phase 1 |
| GRUB/Plymouth/greeter | not built | Phase 1–2 |
| Calamares branding | not built | Phase 2 |
| Installer slideshow | optional | Phase 3 |

## Do not

- Do not use the Debian swirl, Xfce mouse, or any third-party mascot in Otter
  branding.
- Do not imply endorsement by Debian, Xfce, or any otter sanctuary.
- Do not use the name “Otter” for a fork without permission; the trademark
  policy in [`11-community.md`](11-community.md) explains this.
- Do not add seasonal themes, joke modes, or April Fools changes to stable
  releases.
