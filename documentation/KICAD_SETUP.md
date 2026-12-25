# KiCad 10 setup on Debian 13 amd64

## Existing A03 workspace

Use a fresh Bash shell from the repository root. The default system KiCad
is **9.0.2**. Activate the separate installation in each shell before work.

```bash
source /workspace/kicad10/activate && python3 scripts/verification/check_environment.py
```

Stop on failure. Confirm the CLI reports 10.x. The activation script sets
PATH, library and data paths, writable XDG directories and SPICE_SCRIPTS.
It lives outside Git and may be absent on another machine. Close the shell
to return to system defaults. Do not open project files with version 9.

For the optional PCB Python binding use Debian Python in the activated shell.
The build probe should report 10.x. The unmodified Debian Python path finds 9.

```bash
PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages /usr/bin/python3 -c 'import pcbnew; print(pcbnew.GetBuildVersion())'
```

## Fresh machine

Prefer the [Debian backports instructions](https://backports.debian.org/Instructions/)
and [KiCad Debian guidance](https://www.kicad.org/download/debian/).
On a managed Debian 13 host with administration rights, enable signed
trixie-backports main, refresh APT and inspect versions before installation.
These are administrator instructions, untested as root in this workspace.

```bash
apt update
apt policy kicad kicad-symbols kicad-footprints kicad-templates
apt -s install -t trixie-backports kicad kicad-symbols kicad-footprints kicad-templates ngspice
```

Proceed with the same install command without `-s` only if the simulation
selects KiCad 10 and matching libraries. Add matching kicad-packages3d if
component models are needed. Run the preflight again in the resulting shell.

## A03 unprivileged installation record

The host already provided most runtime dependencies. We verified Debian
trixie and trixie-backports InRelease signatures with sqv and the Debian
archive keyring, checked the amd64 Packages.xz SHA-256 against each signed
release and checked every downloaded .deb against its package index.
Use current signed indexes from https://deb.debian.org/debian/ and stop on
verification failure. Extract with `dpkg-deb -x PACKAGE.deb /workspace/kicad10`
into a new prefix. This leaves system packages unchanged.

- Backports supplied kicad 10.0.9, kicad-symbols and kicad-footprints 10.0.9,
  kicad-templates 10.0.0, ngspice and libngspice0 47.
- Debian stable supplied libwxgtk-webview3.2-1t64, libwebkit2gtk-4.1-0,
  libjavascriptcoregtk-4.1-0, libharfbuzz-icu0, libhyphen0,
  libmanette-0.2-0 and libhidapi-hidraw0. Check the CLI and both
  _eeschema.kiface and _pcbnew.kiface with ldd after activation.
  Help alone missed a missing WebView dependency.

To recreate the shell settings, save this block as /workspace/kicad10/activate.

```bash
K=/workspace/kicad10/usr
export PATH="$K/bin:$PATH"
export LD_LIBRARY_PATH="$K/lib/x86_64-linux-gnu:$K/lib/x86_64-linux-gnu/kicad"
export KICAD10_SYMBOL_DIR="$K/share/kicad/symbols"
export KICAD10_FOOTPRINT_DIR="$K/share/kicad/footprints"
export KICAD10_TEMPLATE_DIR="$K/share/kicad/template"
export XDG_DATA_DIRS="$K/share:/usr/local/share:/usr/share"
export XDG_CONFIG_HOME="$K/../config" XDG_CACHE_HOME="$K/../cache" XDG_DATA_HOME="$K/../data"
export SPICE_SCRIPTS=/workspace/kicad10/spice
```

Initialize the isolated library tables and relocate the absolute code model
paths in a private copy of spinit once on a fresh installation.

```bash
source /workspace/kicad10/activate
mkdir -p "$XDG_CONFIG_HOME/kicad/10.0" "$SPICE_SCRIPTS"
cp -n "$KICAD10_TEMPLATE_DIR"/{fp,sym}-lib-table "$XDG_CONFIG_HOME/kicad/10.0/"
sed "s| /usr/lib/| $K/lib/|g" "$K/share/ngspice/scripts/spinit" > "$SPICE_SCRIPTS/spinit"
python3 scripts/verification/check_environment.py
```

Repeat the [functional checks](ENVIRONMENT.md) on a disposable template
before relying on a rebuilt installation.
