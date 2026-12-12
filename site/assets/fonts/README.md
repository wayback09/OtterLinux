Self-hosted fonts
=================

The site loads two typefaces locally. No requests go to Google Fonts or any
other third party.

| File | Family | Source |
|------|--------|--------|
| `fraunces-latin.woff2` | Fraunces, roman | <https://github.com/undercasetype/Fraunces> |
| `fraunces-italic-latin.woff2` | Fraunces, italic | <https://github.com/undercasetype/Fraunces> |
| `inter-latin.woff2` | Inter | <https://github.com/rsms/inter> |

Both families are licensed under the SIL Open Font License 1.1. The full
licence texts are in `LICENSE-Fraunces.txt` and `LICENSE-Inter.txt`.

Only the Latin subsets are included. If the site is translated, add the
relevant subsets and declare them in `styles.css` rather than switching to a
CDN.
