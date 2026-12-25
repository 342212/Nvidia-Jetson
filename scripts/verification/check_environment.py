"""Print a Linux tool inventory as JSON. Exit 1 for missing required capabilities."""
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


def probe(*args):
    try:
        result = subprocess.run(args, capture_output=True, text=True,
                                errors="replace", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return (result.stdout or result.stderr).strip() if result.returncode == 0 else ""


def version(name):
    if name == "python3":
        return platform.python_version()
    if name in {"git", "gh", "kicad-cli", "ngspice"}:
        flag = {"kicad-cli": "version", "ngspice": "-v"}.get(name, "--version")
        output = probe(name, flag)
        if name == "ngspice":
            match = re.search(r"ngspice-([\d.]+)", output)
            return match[1] if match else None
        return output.splitlines()[0] if output else None
    # Avoid starting GUI applications. Only attribute Debian versions to system paths.
    if shutil.which(name) == "/usr/bin/" + name:
        return probe("dpkg-query", "-W", "-f=${Version}", name) or None
    return None


def inventory(names):
    result = {}
    for name in names:
        path = sys.executable if name == "python3" else shutil.which(name)
        result[name] = {"path": path, "version": version(name) if path else None}
    return result


def main():
    required = inventory(["python3", "git", "kicad-cli"])
    optional = inventory("kicad eeschema pcbnew gh ngspice Xyce xschem freecad "
                         "openscad blender inkscape".split())
    cli = required["kicad-cli"]
    major10 = bool(re.match(r"^10\.", cli["version"] or ""))
    if cli["path"]:
        for name in ("kicad", "eeschema", "pcbnew"):
            tool = optional[name]
            if tool["path"] and Path(tool["path"]).parent == Path(cli["path"]).parent:
                tool["suite_version"] = cli["version"]

    commands = ["", "sch", "pcb", "sch erc", "pcb drc", "sch export pdf",
                "pcb export pdf", "pcb export gerbers", "pcb export step"]
    help_ok = {}
    for cmd in commands:
        output = probe("kicad-cli", *cmd.split(), "--help")
        help_ok[cmd or "root"] = "Usage:" in output

    libraries = {}
    for key, folder in (("SYMBOL", "symbols"), ("FOOTPRINT", "footprints"),
                        ("3DMODEL", "3dmodels"), ("TEMPLATE", "template")):
        path = Path(os.getenv(f"KICAD10_{key}_DIR", "/usr/share/kicad/" + folder))
        libraries[folder] = {"path": str(path), "directory_exists": path.is_dir()}

    ready = major10 and all(help_ok.values()) and bool(required["git"]["version"])
    report = {
        "os": platform.freedesktop_os_release()["PRETTY_NAME"],
        "architecture": platform.machine(), "uid": os.geteuid(),
        "required": required, "optional": optional,
        "python_modules_visible": {m: importlib.util.find_spec(m) is not None
                                   for m in ("pcbnew", "kipy")},
        "library_search_paths": libraries, "cli_help": help_ok,
        "kicad_major_10": major10, "required_cli_preflight_passed": ready,
    }
    print(json.dumps(report, indent=2))
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main())
