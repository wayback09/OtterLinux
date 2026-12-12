# 10 · Security and privacy

## Scope

This document covers the Otter 1.0 desktop image, the update path, the build
and release pipeline, and the project’s public infrastructure. It does not
claim to be a hardened server or a high-assurance operating system.

## Assets

- The user’s files and credentials.
- The installed system and its boot chain.
- The update channel and signing keys.
- The build machine and release artefacts.
- The project’s reputation and domain.
- User trust. This is the asset that is hardest to rebuild.

## Adversaries

| Adversary | Capability | Relevant defenses |
|-----------|------------|-------------------|
| Opportunistic thief | Has the laptop, not the password | LUKS, screen lock, no autologin |
| Malicious website | Browser exploit, phishing | Sandboxed browser, updates, AppArmor, no Flash/Java |
| Local malware | User-level code | AppArmor, least privilege, no world-writable paths |
| Network attacker | MITM, captive portal | HTTPS, signed apt metadata, no remote scripts |
| Compromised mirror | Serves a modified ISO or package | Signatures, checksums, multiple mirrors |
| Supply-chain attacker | Compromises a dependency or build | Pinned sources, reproducible builds, signed artefacts |
| Insider / stolen key | Has a signing key | Offline keys, hardware token, rotation, revocation |
| Physical attacker | Evil maid, USB | FDE (partial in 1.0), Secure Boot (1.1), user awareness |

## Threat model

| Threat | Impact | 1.0 response | Residual risk |
|--------|--------|--------------|---------------|
| Stolen laptop | Data disclosure | Optional LUKS2; screen lock; no autologin | Encryption is optional; `/boot` unencrypted |
| Bad update | Unbootable system | Snapshot before update; previous kernel; rollback | User data changes are not rewound |
| Malicious package | Code execution as root | Signed apt repo; Debian archive; no third-party repos | Debian compromise is out of scope |
| Modified ISO | Malware at install | minisign signatures; checksums; HTTPS | User may skip verification |
| Browser exploit | User-level compromise | Firefox ESR updates; sandbox; AppArmor where available | Browser 0-days happen |
| Phishing | Credential theft | No Otter account; browser warnings; docs | User judgment |
| Evil maid | Boot tampering | FDE for root; Secure Boot not in 1.0 | `/boot` and ESP are unverified |
| Key theft | Malicious release | Offline keys; hardware token; rotation | Sophisticated attacker |
| Telemetry leak | Privacy loss | None | Third-party apps may phone home |
| Lost USB | Live session data | Live session is ephemeral; no persistence | Screen contents visible |
| Disk failure | Data loss | Snapshots are not backups; docs recommend backups | User may not back up |

## Secure defaults

- No network services listening by default except mDNS and IPP for printing.
- No SSH server installed.
- No remote desktop.
- No telemetry, crash reporting, or “anonymous” counters.
- No automatic login on the installed system.
- No root password by default; the user uses `sudo`.
- Firewall default-deny inbound.
- AppArmor enabled.
- Security updates automatic.
- Full-disk encryption offered, not forced.
- Browser telemetry and sponsored content disabled.
- Snapshots before system changes.
- Signed repository metadata.

## Disk encryption

- LUKS2 on the root partition, covering `/` and `/home`.
- `/boot` stays unencrypted in 1.0. ESP is unencrypted.
- Passphrase: minimum 8 characters, strength hint, confirmation.
- Argon2id with cryptsetup defaults; do not weaken KDF parameters.
- No TPM unlock, no keyfile, no recovery key in 1.0.
- Document how to add a second passphrase with `cryptsetup luksAddKey`.
- Suspend/resume must work; the passphrase is not cached across a full
  power-off.
- Hibernation is not supported. If a user enables a swapfile, document that
  the swap contains decrypted memory unless separately encrypted.
- The installer must warn that losing the passphrase means losing the data.
- The live session is not encrypted. Do not enter secrets in a live session on
  an untrusted machine.

### 1.1 considerations

- Encrypted `/boot` with GRUB’s LUKS support, if reliable.
- TPM2 unlock as an opt-in convenience, with a recovery passphrase.
- A printed recovery key workflow, tested.

## Firewall

nftables with a default-deny inbound policy.

```
table inet filter {
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    iif lo accept
    ip protocol icmp accept
    ip6 nexthdr ipv6-icmp accept
    udp sport 67 udp dport 68 accept
    udp dport 5353 accept
    tcp dport 631 accept
  }
  chain forward { policy drop; }
  chain output { policy accept; }
}
```

- mDNS (5353/udp) and IPP (631/tcp) are allowed for printer/scanner
  discovery. Document this and allow users to disable printing discovery.
- No SSH, SMB, VNC, or remote desktop ports.
- No inbound DHCP server.
- Outbound is allowed; the desktop is not a leak-prevention system.
- `ss -tulpn` should show no unexpected listeners.
- The firewall is enabled at boot; `nft list ruleset` shows the rules.

## AppArmor

- Enabled at boot (`apparmor=1 security=apparmor`).
- `apparmor-profiles` and `apparmor-profiles-extra` installed.
- Profiles for core services where they work without breaking the desktop.
- Firefox/Thunderbird profiles only if they pass the QA matrix; do not ship
  half-broken confinement.
- `aa-status` must show profiles loaded.
- Otter tools are user-space scripts; their confinement is not a 1.0 goal.
- Document how to disable AppArmor for a specific profile, not globally.

## Kernel and system hardening

Recommended sysctls (`/etc/sysctl.d/90-otter-security.conf`):

```
kernel.kptr_restrict=2
kernel.dmesg_restrict=1
kernel.yama.ptrace_scope=1
kernel.unprivileged_bpf_disabled=1
net.ipv4.conf.all.rp_filter=1
net.ipv4.conf.all.accept_redirects=0
net.ipv4.conf.all.send_redirects=0
net.ipv4.conf.all.accept_source_route=0
net.ipv6.conf.all.accept_redirects=0
net.ipv6.conf.all.accept_source_route=0
net.ipv4.tcp_syncookies=1
net.ipv4.icmp_echo_ignore_broadcasts=1
fs.protected_hardlinks=1
fs.protected_symlinks=1
fs.protected_fifos=2
fs.protected_regular=2
```

Kernel command line additions:

```
init_on_alloc=1 page_alloc.shuffle=1 randomize_kstack_offset=on
```

- Do not set `kernel.dmesg_restrict=1` without checking `otter logs`; it reads
  journald, not dmesg.
- Do not set `ptrace_scope=2` by default; it breaks common debugging.
- Do not enable `lockdown=confidentiality` in 1.0; it breaks firmware updates
  and some drivers.
- Keep `mitigations=auto`; do not disable CPU mitigations for performance.
- Do not use `init_on_free=1` by default; measure the performance cost first.

## Updates and signing

- APT metadata is signed by Debian and by the Otter repository key.
- Sources use `signed-by`, never `trusted=yes`.
- ISO checksums are signed with minisign.
- Publish fingerprints and verification commands.
- Verify artefacts on a clean machine before announcing a release.
- Keep old repository metadata for downgrades.
- Rotate keys on a schedule and on suspicion.
- Never serve an unsigned development ISO as stable.

## Secure Boot

Otter 1.0 does **not** support Secure Boot. The installer and docs say so
before the user starts.

For 1.1, evaluate:

| Path | Pros | Cons |
|------|------|------|
| Microsoft-signed shim + Otter-signed GRUB/kernel | Works with Secure Boot on by default | Requires Microsoft review; key management; shim vulnerabilities |
| MOK enrollment of an Otter key | No Microsoft dependency | User must enroll a key; firmware UI varies |
| Firmware key enrollment | Full control | Risky for users; easy to brick trust |
| Keep Secure Boot off | Simple and honest | Many laptops require a settings change |

Do not announce a path until it is tested on at least five machines and the
recovery flow is documented.

## Browser and mail privacy

Firefox ESR:

- Telemetry, studies, crash reporting, and sponsored content disabled via
  `policies.json`.
- Homepage is local; no network request on launch.
- Search: DuckDuckGo; the query goes to DuckDuckGo only when the user searches.
- No Pocket, no account prompt, no default-browser nag.
- uBlock Origin recommended, not preinstalled.
- PDFs open in Evince by default.
- Hardware video decoding enabled where supported.

Thunderbird:

- Telemetry and crash reporting off.
- No account wizard on first launch.
- No RSS/chat/calendar by default.
- OpenPGP available, not configured automatically.

## Supply chain

- Build from a pinned Debian snapshot for releases.
- Pin the build container by digest.
- Record package versions and checksums in the manifest.
- Build twice and compare.
- Sign the ISO and repository metadata offline.
- Publish an SBOM (SPDX) when the tooling is ready.
- No `curl | sh`, no unpinned Git dependencies, no third-party apt repos.
- Flatpak comes from Flathub; document that it is a separate trust domain.
- Firmware comes from Debian’s non-free-firmware archive; do not bundle random
  vendor blobs.

## Build machine and keys

- Full-disk encryption on the build machine.
- Minimal install; no casual browsing on the signing account.
- Build in a VM or privileged container; snapshot before release builds.
- Signing keys offline or on a hardware token.
- No private keys in git, CI, chat, or cloud storage.
- Back up keys offline; store the revocation certificate separately.
- Rotate keys if a machine is lost or a build is suspicious.
- Limit SSH access to keys; no password login.

## Vulnerability disclosure

- Contact: `security@otterlinux.org` (to be created before 0.9).
- PGP key fingerprint published on the website.
- Acknowledge within 3 business days.
- Triage within 7 days.
- Fix target: 90 days for critical/high, coordinated with the reporter.
- Credit the reporter unless they prefer otherwise.
- Publish an advisory for issues that affect users.
- Request CVE IDs for Otter-specific issues; coordinate with Debian for
  inherited packages.
- Safe harbor for good-faith research that respects privacy and does not
  disrupt users.
- No bug bounty in 1.0; credit and thanks.

## Incident response

1. **Verify.** Reproduce, assess severity, identify affected versions.
2. **Contain.** Yank the download link if needed; keep the files for
   forensics; publish a short notice.
3. **Fix.** Patch, test, rebuild, sign.
4. **Publish.** Advisory, fixed artefacts, checksums, upgrade instructions.
5. **Rotate.** If a key or build machine is involved, rotate keys and
   re-sign.
6. **Review.** Write a postmortem; update the threat model and tests.

Do not delete evidence. Do not silently replace an ISO. Do not blame the
reporter.

## Privacy

Otter Linux does not collect, transmit, or sell personal data. There is no
telemetry, no account, and no crash upload.

Network connections in a default install:

| Connection | When | Data |
|------------|------|------|
| Debian/Otter apt mirrors | Update check/install | IP, package requests |
| Flathub | Only if enabled | IP, app requests |
| fwupd/LVFS | Only if the user checks firmware | IP, hardware IDs |
| NTP | Boot and periodically | IP, time query |
| NetworkManager connectivity check | Network join | IP, HTTP request to Debian’s endpoint |
| DuckDuckGo | Only when the user searches | Search query, IP |
| Websites | Only when the user visits | Normal web traffic |

No Otter-specific analytics, no unique ID, no “phone home”. The website has no
trackers and self-hosts its fonts.

Privacy policy text for the website and docs:

> Otter Linux does not collect, transmit, or sell any personal data. There is
> no telemetry. The project does not operate an account system. Third-party
> services you choose to use (your browser’s search engine, Flathub, your
> email provider) have their own policies.

## Logging

- journald is persistent with a size cap (1 GB) so `otter logs` works after a
  reboot.
- Logs stay local. `otter logs` prints to the terminal; the user decides
  whether to share.
- No remote logging, no crash upload.
- The installer writes a log to the target for diagnosis; it contains no
  passwords.
- Clear shell history and logs after install; do not leave the live user’s
  data on the target.

## Physical security

- FDE is optional; recommend it for laptops.
- Lock on suspend and after 5 minutes.
- No autologin on the installed system.
- A BIOS/UEFI password and disabled USB boot are user choices, not defaults.
- The live USB is not encrypted; do not use it for sensitive work.
- Document that a running system with an unlocked disk is not protected
  against physical access.

## What Otter does not claim

- It is not a hardened server.
- It is not a high-assurance or certified OS.
- It does not protect against a compromised Debian archive or a compromised
  CPU/firmware.
- It does not make the user anonymous.
- It does not guarantee data recovery.
- It does not support Secure Boot in 1.0.
- It does not audit every Flatpak app.
- It does not replace backups.

## Security checklist for 1.0

- [ ] AppArmor enabled and profiles loaded.
- [ ] nftables default-deny inbound; no unexpected listeners.
- [ ] No SSH server; no remote desktop.
- [ ] Security updates enabled; no auto reboot.
- [ ] LUKS2 install tested; passphrase prompt works with non-US keyboard.
- [ ] Screen lock on suspend and after 5 minutes.
- [ ] No autologin on installed systems.
- [ ] Firefox/Thunderbird telemetry disabled and verified.
- [ ] No Otter telemetry or accounts.
- [ ] APT repo signed; sources use `signed-by`.
- [ ] ISO checksums signed; verification tested on a clean machine.
- [ ] Signing keys offline; no keys in git or CI.
- [ ] Build from a pinned snapshot for the release.
- [ ] Package manifest and build log archived.
- [ ] Disclosure policy published; security contact works.
- [ ] Privacy policy published.
- [ ] Incident response steps written and rehearsed.
- [ ] `otter doctor` reports security-relevant issues.
