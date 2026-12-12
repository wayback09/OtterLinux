# 11 · Documentation, community, and legal

## Documentation

Documentation is part of the product. A release candidate is not ready until
the docs describe what the image actually does.

### Inventory for 1.0

| Document | Audience | Location |
|----------|----------|----------|
| Website | Everyone | `site/` |
| Plan | Contributors | `PLAN.md`, `plan/` |
| Install guide | New users | `docs/install.md` |
| First run | New users | `docs/first-run.md` |
| User guide | Everyone | `docs/using-otter.md` |
| Recovery guide | Everyone | `docs/recovery.md` |
| Updates guide | Everyone | `docs/updates.md` |
| Hardware notes | Buyers/tinkerers | `docs/hardware.md` |
| The Dam man pages | CLI users | `man/` |
| Build guide | Contributors | `distro/README.md`, `plan/08-build.md` |
| Contributing | Contributors | `CONTRIBUTING.md` |
| Security policy | Researchers | `SECURITY.md` |
| Code of conduct | Community | `CODE_OF_CONDUCT.md` |
| Release notes | Everyone | `docs/releases/1.0.md` |
| Upgrade guide | 1.0 users | `docs/upgrade-1.1.md` |
| Licence | Everyone | `LICENSE` |

### Principles

- **Plain language.** Short sentences. Define jargon the first time.
- **Show the command.** Every instruction is copy-pasteable.
- **Say what can go wrong.** Warn before destructive steps, not after.
- **Match the ISO.** Screenshots and menu names come from the release.
- **Versioned.** Docs for 1.0 stay available after 1.1 ships.
- **Accessible.** Headings, alt text, contrast, keyboard navigation, no
  content that only works on hover.
- **Offline-friendly.** The install and recovery guides ship in the image as
  HTML or plain text; the website is not required to fix a broken system.

### Docs-as-code

- Markdown in `docs/`.
- The website build can render selected docs later; 1.0 keeps the site pages
  and the Markdown in sync manually.
- Every docs change goes through the same review as code.
- Screenshots are stored in `docs/images/` with a source note.
- A docs check in CI: broken links, missing images, spelling (optional).

### Style

- Second person: “You can…”, not “The user can…”.
- Present tense: “The installer asks…”, not “will ask”.
- No marketing superlatives.
- No “simply”, “just”, or “obviously”.
- River metaphors at most once per page.
- Use the product names exactly: Otter Linux, Xfce, Debian, The Dam, `paw`,
  `den`, `current`, `otter`, `riffle`.

## Translations

- Source language: English (US).
- Platform: Weblate, self-hosted or hosted, with review by native speakers.
- Priority for 1.0: German, French, Spanish, Portuguese (Brazil).
- Next: Italian, Dutch, Polish, Swedish, Turkish, Japanese.
- RTL (Arabic, Hebrew) is a 1.1 test target.
- Translate the website, installer, The Dam, and user docs. Do not translate
  command names or config keys.
- Keep a glossary: snapshot, rollback, panel, workspace, installer, update
  channel.
- Do not machine-translate a release without review.
- Credit translators in release notes.

## Accessibility

Accessibility is a release gate, not a nice-to-have.

- Orca installed and working in the live session and installer.
- Keyboard-only install and first run.
- High-contrast theme, large text, 125% scaling.
- Visible focus everywhere; no keyboard traps.
- WCAG AA contrast in both themes.
- Reduced motion respected.
- Alt text for every image on the website and in docs.
- Captions/transcripts for any video (1.1).
- Test with a screen reader on at least two machines.
- Publish an accessibility statement with known gaps.

## Community

### Channels

- **Issue tracker:** GitHub Issues for bugs and tasks.
- **Discussions:** GitHub Discussions for questions and ideas.
- **Matrix room:** optional, bridged to Discussions; not a support contract.
- **Mailing list:** release announcements only, low volume.
- **No Discord, no Slack, no private support groups.** They fragment history
  and exclude people who do not want another account.

### Support expectations

- Community support, best effort.
- No paid support in 1.0.
- Security reports go to the private security contact, not the public tracker.
- Response times are not guaranteed; the docs say so.
- Bugs need: version, hardware, steps, expected/actual, logs.
- A good bug report is a gift; thank people.

### Code of conduct

- Contributor Covenant 2.1.
- Enforcement by the maintainer, with a second person once a steering group
  exists.
- Reports go to `conduct@otterlinux.org` (to be created).
- Zero tolerance for harassment, doxxing, or bad-faith security disclosures.

### Contributions

- DCO sign-off (`git commit -s`), no CLA.
- Small, focused pull requests.
- One logical change per commit.
- Tests for behaviour changes; docs for user-visible changes.
- Review by the maintainer; a second reviewer for security-sensitive changes
  once available.
- First issues labelled `good first issue`.
- Credit contributors in release notes.

### Governance

**Now:** benevolent dictator (the maintainer) with a public decision log.

**Later:** a steering group of 3–5 regular contributors when there are regular
contributors, with a written charter.

**Decisions:**

- Small decisions: issue or PR discussion.
- Significant decisions: a short RFC in `docs/rfcs/`, open for 7 days.
- The decision log records the outcome, date, and rationale.
- Reversing a decision requires a new entry, not a silent edit.

**Roadmap:** public, but not a contract. The maintainer sets priorities and
explains trade-offs.

## Money

Costs:

| Item | Estimated |
|------|-----------|
| Domain (`otterlinux.org`) | $15/year |
| Static hosting / mirrors | $0–20/month |
| Repository hosting | $0–10/month |
| Code signing (hardware token) | $50–100 one-time |
| Build machine | $700–2,500 one-time |
| Test laptops | $300–1,000 one-time |
| USB sticks, labels, shipping | $100/year |

Funding policy:

- No ads, no sponsored defaults, no venture capital.
- Donations cover infrastructure and hardware, not salaries.
- Open Collective or Liberapay once there is something to fund.
- Publish a simple income/expense note annually.
- Do not sell user data. There is none.

## Legal

### Licensing

| Asset | Licence |
|-------|---------|
| Distribution code, build scripts, The Dam | GPL-3.0-or-later |
| Website source and build script | MIT |
| Documentation | CC BY-SA 4.0 |
| Name, logo, mascot, original artwork | CC BY-SA 4.0 + trademark policy |
| Upstream packages | Their own licences |
| Fonts | SIL OFL 1.1 |

- Include copyright and licence files in packages.
- Provide source for GPL binaries (the repository is the source).
- Do not ship proprietary firmware outside Debian’s non-free-firmware archive.
- Keep `debian/copyright` accurate.

### Trademark policy

- The name “Otter Linux”, the otter face mark, and Rill are project marks.
- You may redistribute unmodified ISOs and refer to the project truthfully.
- You may fork the code under the GPL; a fork must use a different name and
  mark, and must not imply endorsement.
- Commercial use of the marks requires written permission.
- Community meetups and reviews may use the name and mark to refer to the
  project.
- No merchandise with the mark without permission.

### Debian and upstream

Otter Linux is independent. It is not affiliated with Debian, the Xfce
project, or any otter sanctuary. Debian is a registered trademark of Software
in the Public Interest. Xfce is a trademark of its respective owners.

Include this disclaimer on the website, in the installer’s about panel, and in
the release notes.

### Privacy and data protection

- No personal data collection.
- No account system.
- The website has no analytics, no cookies, no third-party fonts.
- If a mailing list is added, it is opt-in and deletable.
- Publish a privacy policy before 1.0.

### Export and cryptography

Otter includes standard cryptographic software (LUKS, TLS, OpenPGP). It is
published as free software. Do not add export-controlled proprietary
cryptography. Follow applicable law; do not provide legal advice.

### Contributions and copyright

- Contributors retain copyright and sign off with the DCO.
- No copyright assignment.
- The project licence is irrevocable for published versions.

## Release communication

- Release notes: what changed, what broke, how to upgrade, checksums.
- A short blog post for minor releases; a longer one for 1.0.
- Security advisories separate from feature notes.
- No countdowns, no hype cycles, no artificial scarcity.
- Announce on the website, mailing list, and Discussions.
- Thank testers and translators by name (with permission).

## Community health metrics

No telemetry. Use public signals:

- Open issues and time to first response.
- Contributors per release.
- Test machines in the QA log.
- Translations completed.
- Release cadence vs plan.
- Documentation gaps reported by users.

Do not optimise for stars, downloads, or social media engagement.

## First community milestones

1. Public repository and issue tracker.
2. `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`.
3. Three testers with old laptops.
4. First public development screenshot.
5. First beta ISO with a feedback form.
6. Five external bug reports fixed.
7. One external contributor with a merged change.
8. Translation project open for German and French.
9. 50 machines in the QA log.
10. 1.0 release with signed artefacts and a verification guide.
