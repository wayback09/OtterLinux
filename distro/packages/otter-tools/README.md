# otter-tools

Python 3 implementation of **The Dam** — the five Otter Linux system tools
(`otter`, `den`, `current`, `paw`, `riffle`) and their shared standard-library
helper `otterlib.py`.

See [`../../../plan/07-the-dam.md`](../../../plan/07-the-dam.md) for the full
CLI and packaging specification.

## Current status

Implemented:
- `src/otterlib.py` — shared helpers, config I/O, exit codes, command runner
- `src/otter` — system summary, `doctor`, `logs`, `about`
- `src/den` — unified `apt` + Flatpak software management
- `src/riffle` — light/dusk/accent theme switcher
- `src/current` — snapshot-backed system updates and rollback
- `src/paw` — first-run welcome wizard (GTK3 with CLI fallback)
- `tests/` — `unittest` suite (standard library only)

- `debian/` — packaging, built by `distro/scripts/build-packages.sh`

Planned:
- Section-1 man pages and bash completions

## Running from the repository

```sh
./distro/packages/otter-tools/src/otter
./distro/packages/otter-tools/src/otter doctor
./distro/packages/otter-tools/src/otter --version
```

## Running the unit tests

```sh
python3 -m unittest discover -s distro/packages/otter-tools/tests -v
```
