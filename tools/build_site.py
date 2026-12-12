#!/usr/bin/env python3
"""Build the Otter Linux static site.

Run from the project root:
    python3 tools/build_site.py

Source lives in src/ (shell + one body file per page). Output is written
into site/ as plain, standalone HTML that can be hosted anywhere.
"""

from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
SITE = ROOT / "site"
BASE = "https://wayback09.github.io/OtterLinux/"

PAGES = {
    "index.html": ("index", "Otter Linux — a small, calm Linux that grows on you",
                   "Otter Linux 1.0 “Riverbend” is a small, calm desktop built on Debian stable. Quiet updates, boot-time rollback, and no telemetry."),
    "features.html": ("features", "Why Otter — Otter Linux",
                      "A closer look at Otter Linux: quiet updates, snapshot rollback, a lean Xfce desktop, Debian’s packages, and zero telemetry."),
    "download.html": ("download", "Download — Otter Linux 1.0 “Riverbend”",
                      "Otter Linux 1.0 “Riverbend” is still in development. Check the release status, planned editions, requirements, and how to build it yourself."),
    "docs.html": ("docs", "Documentation — Otter Linux",
                  "Preview documentation for Otter Linux: install, first run, the otter, den, current, paw, and riffle tools, recovery, and troubleshooting."),
    "roadmap.html": ("roadmap", "Roadmap — Otter Linux",
                     "The Otter Linux release roadmap: Pebble, Brook, Rapids, Riverbend, Oxbow, and Estuary — plus how to help."),
    "plan.html": ("plan", "The plan — Otter Linux",
                  "The working plan for Otter Linux: vision, principles, editions, technical foundation, software, release engineering, quality, and risks."),
    "about.html": ("about", "About — Otter Linux",
                   "Why Otter exists, what it believes, who Rill the otter is, and the licences and disclaimers behind the project."),
    "404.html": ("404", "Lost tributary — Otter Linux",
                 "This page doesn’t exist. Follow the river back to Otter Linux."),
}

ICONS = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "shield": '<path d="M12 3 4.5 6v5.4c0 4.6 3.2 7.8 7.5 9.6 4.3-1.8 7.5-5 7.5-9.6V6L12 3Z"/><path d="m9 12 2 2 4-4"/>',
    "leaf": '<path d="M20 4C10 4 4 9 4 18c9 0 16-4 16-14Z"/><path d="M4 20c2.5-6.5 6.5-10.5 13-13"/>',
    "layers": '<path d="m12 3-9 5 9 5 9-5-9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 16 9 5 9-5"/>',
    "box": '<path d="M21 8 12 3 3 8v8l9 5 9-5V8Z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>',
    "download": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M4 19h16"/>',
    "terminal": '<path d="M4 5h16v14H4z"/><path d="m7 10 3 2-3 2"/><path d="M13 15h4"/>',
    "heart": '<path d="M12 21s-7-4.5-7-9a4 4 0 0 1 7-2.6A4 4 0 0 1 19 12c0 4.5-7 9-7 9Z"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3.5 9h17M3.5 15h17"/><path d="M12 3c2.5 2.5 3.8 5.7 3.8 9S14.5 18.5 12 21c-2.5-2.5-3.8-5.7-3.8-9S9.5 5.5 12 3Z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "feather": '<path d="M20 4c-6 0-12 3-12 10v3h3c7 0 9-6 9-13Z"/><path d="M4 20 14 10"/>',
    "refresh": '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
    "gauge": '<path d="M12 14l4-4"/><path d="M3.5 18a9 9 0 1 1 17 0"/>',
    "lock": '<rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v18H6a2 2 0 0 1-2-2V5Z"/><path d="M8 7h7M8 11h7"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5a3 3 0 0 1 0 6M17.5 14A5.5 5.5 0 0 1 21 19"/>',
    "monitor": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
    "cpu": '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
    "usb": '<path d="M12 3v12"/><path d="m9 6 3-3 3 3"/><circle cx="12" cy="17" r="2"/><path d="M12 19v2"/>',
    "sparkle": '<path d="M12 3l2.2 5.8L20 11l-5.8 2.2L12 19l-2.2-5.8L4 11l5.8-2.2L12 3Z"/>',
    "alert": '<path d="M12 4 2.8 20h18.4L12 4Z"/><path d="M12 10v4M12 17.5v.1"/>',
    "external": '<path d="M14 4h6v6"/><path d="M20 4 11 13"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "palette": '<path d="M12 3a9 9 0 1 0 0 18h1.5a2.5 2.5 0 0 0 0-5H12a2 2 0 0 1 0-4h4a5 5 0 0 0 5-5c0-2.2-3.8-4-9-4Z"/><circle cx="7.5" cy="10" r=".8"/><circle cx="10" cy="6.5" r=".8"/><circle cx="15" cy="7" r=".8"/>',
    "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13 5l-2 14"/>',
    "wrench": '<path d="M14.5 6.5a4 4 0 1 1-5 5L4 17l3 3 5.5-5.5a4 4 0 0 0 5-5l-3 3-2-2 2-3Z"/>',
}

ICON_RE = re.compile(r"\[\[icon:([a-z]+)\]\]")


def icon_sub(text: str) -> str:
    def repl(m):
        name = m.group(1)
        body = ICONS.get(name, ICONS["sparkle"])
        return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
                'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + '</svg>')
    return ICON_RE.sub(repl, text)


def build() -> None:
    SITE.mkdir(parents=True, exist_ok=True)
    shell = (SRC / "shell.html").read_text(encoding="utf-8")

    for filename, (slug, title, desc) in PAGES.items():
        body_path = SRC / "pages" / f"{slug}.html"
        body = body_path.read_text(encoding="utf-8")
        canonical = BASE if slug == "index" else BASE + filename
        if slug == "404":
            title = "Lost tributary — Otter Linux"
        html = (shell
                .replace("{{TITLE}}", title)
                .replace("{{DESC}}", desc)
                .replace("{{CANONICAL}}", canonical)
                .replace("{{ROBOTS}}", '<meta name="robots" content="noindex">' if slug == "404" else "")
                .replace("{{BODY}}", body))
        html = icon_sub(html)
        if "{{" in html:
            raise SystemExit(f"build_site: unsubstituted token left in {filename}")
        (SITE / filename).write_text(html, encoding="utf-8")
        print(f"built {filename}")

    plan = ROOT / "PLAN.md"
    if plan.exists():
        shutil.copyfile(plan, SITE / "PLAN.md")
        print("copied PLAN.md")


if __name__ == "__main__":
    build()
