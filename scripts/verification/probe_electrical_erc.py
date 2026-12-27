"""Measure unmodified KiCad 10.0.9 ERC defaults with disposable generic one-pin parts."""
import argparse
import itertools
import json
import os
import subprocess
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
TYPES = ("input", "output", "bidirectional", "tri_state", "passive", "power_in", "power_out",
         "open_collector", "open_emitter", "unspecified", "no_connect")


def uid(n):
    return str(uuid.UUID(int=n))


def fields(ref, typ):
    return f'''(property "Reference" "{ref}" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
        (property "Value" "{typ}" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))'''


def part(t, prefix):
    return f'''(symbol "{prefix}{t}" (in_bom yes) (on_board yes)
      {fields("X", t)}
      (symbol "{t}_1_1"
        (pin {t} line (at 0 0 0) (length 2.54)
          (name "TEST" (effects (font (size 1 1))))
          (number "1" (effects (font (size 1 1)))))))'''


def fixture(directory, types, marker=False):
    directory.mkdir()
    stem = "probe"
    used = sorted(set(types))
    library = "\n".join(part(t, "") for t in used)
    (directory/"Experiment.kicad_sym").write_text(
        f'(kicad_symbol_lib (version 20251024) (generator "probe") {library})')
    (directory/"sym-lib-table").write_text('''(sym_lib_table (version 7)
      (lib (name "Experiment") (type "KiCad") (uri "${KIPRJMOD}/Experiment.kicad_sym") (options "") (descr "")))''')
    (directory/"probe.kicad_pro").write_text('{}\n')
    local = "\n".join(part(t, "Experiment:") for t in used)
    nodes = []
    for i, t in enumerate(types):
        x = 50.8 + 25.4*i
        ref = f"X{i+1}"
        nodes.append(f'''(symbol (lib_id "Experiment:{t}") (at {x:.2f} 50.8 0) (unit 1)
           (in_bom yes) (on_board yes) (dnp no) (uuid "{uid(10+i)}")
           {fields(ref, t)} (pin "1" (uuid "{uid(20+i)}"))
           (instances (project "{stem}" (path "/{uid(1)}" (reference "{ref}") (unit 1)))))''')
        if i:
            nodes.append(f'''(wire (pts (xy {x-25.4:.2f} 50.8) (xy {x:.2f} 50.8))
             (stroke (width 0) (type default)) (uuid "{uid(30+i)}"))''')
    if marker:
        nodes.append(f'(no_connect (at 50.8 50.8) (uuid "{uid(40)}"))')
    sch = directory/"probe.kicad_sch"
    sch.write_text(f'''(kicad_sch (version 20260306) (generator "probe") (uuid "{uid(1)}")
      (paper "A4") (lib_symbols {local}) {" ".join(nodes)}
      (sheet_instances (path "/" (page "1"))))''')
    return sch


def experiment(base, label, types, marker=False):
    d = base/label
    sch = fixture(d, types, marker)
    # Isolate libraries and caches without changing ERC defaults.
    config = d/"config"/"kicad"/"10.0"
    config.mkdir(parents=True)
    (config/"sym-lib-table").write_text("(sym_lib_table (version 7))\n")
    env = dict(os.environ, XDG_CONFIG_HOME=str(d/"config"), XDG_CACHE_HOME=str(d/"cache"))
    cmd = ["kicad-cli", "sch", "erc", "--format", "json", "--severity-all", "--exit-code-violations",
           "-o", "erc.json", sch.name]
    run = subprocess.run(cmd, cwd=d, env=env, capture_output=True, text=True, timeout=90)
    if run.returncode not in (0, 5):
        raise RuntimeError((label, run.stdout, run.stderr))
    doc = json.loads((d/"erc.json").read_text())
    violations = [v for sheet in doc["sheets"] for v in sheet["violations"]]
    if not doc["sheets"] or bool(violations) != (run.returncode == 5) or any(v.get("excluded") for v in violations):
        raise ValueError(label)
    if any("lib_" in v["type"] or "symbol_" in v["type"] for v in violations):
        raise ValueError((label, violations))
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", "probe.xml",
                    sch.name], cwd=d, env=env, check=True, capture_output=True, timeout=90)
    xml = ET.parse(d/"probe.xml")
    nets = xml.findall("nets/net")
    nodes = xml.findall("nets/net/node")
    if len(xml.findall("components/comp")) != len(types) or len(nodes) != len(types):
        raise ValueError(("fixture connectivity", label))
    actual = sorted(n.get("pintype", "").split("+")[0] for n in nodes)
    if actual != sorted(types):
        raise ValueError(("fixture pin type", label, actual))
    if "no_connect" in types and len(types) > 1:
        # KiCad may split a physically wired NC into standalone nets. Require
        # the wire violation instead of misreading the export as a valid open.
        if not any(v["type"] == "no_connect_connected" for v in violations):
            raise ValueError(("wired NC not detected", label))
    elif len(nets) != 1:
        raise ValueError(("disconnected fixture", label))
    return dict(case=label, pins=types, marker=marker, exit_code=run.returncode,
                xml_net_sizes=sorted(len(n) for n in nets),
                violations=sorted((dict(rule=v["type"], severity=v["severity"], description=v["description"])
                                   for v in violations), key=lambda v: (v["rule"], v["description"])))


def run(base):
    version = subprocess.check_output(["kicad-cli", "version"], text=True).strip()
    if version != "10.0.9" or base.resolve().is_relative_to(ROOT) or base.exists():
        raise ValueError("Require 10.0.9 and a new directory outside the repository")
    base.mkdir(parents=True, mode=0o700)
    cases = []
    for t in TYPES:
        cases.extend([(t+"-open", [t], False), (t+"-marked", [t], True)])
    cases.extend((a+"-"+b, [a, b], False) for a, b in itertools.combinations_with_replacement(TYPES, 2))
    cases.extend([("marked-wire", ["input", "output"], True),
                  ("two-sinks-and-input", ["open_collector", "input", "open_collector"], False),
                  ("two-drivers-and-load", ["output", "passive", "output"], False)])
    base = base.resolve()
    with ThreadPoolExecutor(max_workers=3) as workers:
        rows = list(workers.map(lambda case: experiment(base, *case), cases))
    profiles = [json.loads((base/r["case"]/"erc.json").read_text()) for r in rows]
    profile = {k: profiles[0][k] for k in ("ignored_checks", "included_severities", "kicad_version")}
    if any(p[k] != v for p in profiles for k, v in profile.items()):
        raise ValueError("inconsistent ERC configuration")
    result = dict(kicad=version, configuration={"project": {}, "erc": "KiCad factory project defaults",
                  **profile, "libraries": "Isolated generic one-pin symbols",
                  "overrides": [], "exclusions": [], "arguments": "--format json --severity-all --exit-code-violations",
                  "connectivity_check": "kicadxml node count and pin types per case"},
                  cases=len(rows), clean=sum(not r["violations"] for r in rows),
                  severity=Counter(v["severity"] for r in rows for v in r["violations"]), experiments=rows)
    (base/"C02V_erc_experiments.json").write_text(json.dumps(result, sort_keys=True, indent=2)+"\n")
    print({k: v for k, v in result.items() if k != "experiments"})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    run(cli.parse_args().out)
