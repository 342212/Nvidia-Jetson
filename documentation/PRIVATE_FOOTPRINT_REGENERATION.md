# C03-C · Private inspection only

This task authorizes the isolated P3737 A05 J3 geometry inspection.
Keep all populated inputs and outputs outside the repository. The
original C03-B contract and production Gate 9 hold remain unchanged.

## Recovered Linux launch configuration

Use this only for the extracted Debian installation in this Cloud workspace.
The system install includes 9.0.2 plugins. Selecting just the 10.0.9
executable allowed the GUI to load an incompatible shared object.
The recovered crash trace entered both libkicommon.so.9.0.2 and
libkicommon.so.10.0.9. KiCad 10.0.9 common/paths.cpp,
GetStockPlugins3DPath, uses APPDIR to find its matching plugin directory.
The tested root yields /workspace/kicad10/usr/lib/x86_64-linux-gnu/kicad/plugins/3d.
Do not change system plugins or global tables.

In a desktop Bash session, define PRIVATE_CONFIG as a fresh private copy
of the pinned configuration directory and PROJECT as a disposable copy
of the inspection project. Never open the preserved run1 for editing.

```bash
source /workspace/kicad10/activate
export XDG_CONFIG_HOME="${PRIVATE_CONFIG:?}"
export PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages
export APPDIR=/workspace/kicad10
export KICAD_STOCK_DATA_HOME=/workspace/kicad10/usr/share/kicad
export PYTHONFAULTHANDLER=1 LIBGL_ALWAYS_SOFTWARE=1
cd "${PROJECT:?}"
/workspace/kicad10/usr/bin/pcbnew ORION-Footprint-Inspection.kicad_pcb
```

These settings are specific to the Cloud installation. Windows users
should use the installed KiCad 10.0.9 application and the ZIP guide.
