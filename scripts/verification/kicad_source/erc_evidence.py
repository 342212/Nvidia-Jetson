"""Seal native CLI runs. Verification never invokes KiCad or modifies input files."""
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import os
import subprocess

from .schematic_reader import sha

ERC = ["sch", "erc", "--format", "json", "--severity-all", "--exit-code-violations", "-o", "erc.json"]
XML = ["sch", "export", "netlist", "--format", "kicadxml", "-o", "net.xml"]


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def configuration(project):
    p = json.loads(project.read_text())
    return {key: p[key] for key in p if key.startswith("erc") or "exclusion" in key}


def capture(d):
    # Only invoked by the synthetic runner, on a new fixture.
    d = d.resolve()
    cfg = d/"config"/"kicad"/"10.0"
    cfg.mkdir(parents=True)
    (cfg/"sym-lib-table").write_text("(sym_lib_table (version 7))\n")
    (d/"tmp").mkdir()
    env = dict(os.environ, TMPDIR=str(d/"tmp"), XDG_CONFIG_HOME=str(d/"config"), XDG_CACHE_HOME=str(d/"cache"), LC_ALL="C")
    version = subprocess.check_output(["kicad-cli","version"], text=True, env=env).strip()
    if version != "10.0.9":
        raise RuntimeError("Require KiCad CLI 10.0.9")
    project = d/"test.kicad_pro"
    setup = configuration(project)
    manifest = dict(version=version, time=datetime.now(timezone.utc).isoformat(), project=project.name,
                    root="test.kicad_sch", configuration=setup, config_sha256=fingerprint(setup),
                    inputs={p.name:sha(p) for p in sorted(d.iterdir()) if p.is_file() and p.name != "expected.json"}, commands=[])
    for args, valid in [(ERC,(0,5)), (XML,(0,))]:
        cmd = ["kicad-cli", *args, manifest["root"]]
        run = subprocess.run(cmd, cwd=d, capture_output=True, text=True, env=env, timeout=90)
        manifest["commands"].append(dict(argv=cmd, exit=run.returncode))
        if run.returncode not in valid:
            (d/"failure.txt").write_text(run.stdout+run.stderr)
            manifest["rejected"] = True
            break
    if not manifest.get("rejected"):
        doc = json.loads((d/"erc.json").read_text())
        manifest.update(report_sha256=sha(d/"erc.json"), netlist_sha256=sha(d/"net.xml"),
                        report_format="json", **profile(doc))
    (d/"evidence.json").write_text(json.dumps(manifest, indent=2, sort_keys=True)+"\n")
    return manifest


def profile(doc):
    violations = [v for s in doc["sheets"] for v in s["violations"]]
    return dict(ignored=doc["ignored_checks"], included=doc["included_severities"],
                excluded=sum(bool(v.get("excluded")) for v in violations),
                counts=Counter(v["severity"] for v in violations))

# Reference profile observed in the C02-V 10.0.9 run, not learned from the input.
DEFAULT_IGNORED = {"single_global_label", "four_way_junction", "simulation_model_issue", "footprint_filter"}


def validate(manifest, inputs, root, project, erc, xml, setup, report):
    """Compare against a trusted run record, never create evidence during verification."""
    problems = []
    for key, value in dict(version="10.0.9", root=root.name, project=project.name,
                           config_sha256=fingerprint(setup), configuration=setup,
                           report_sha256=sha(erc), netlist_sha256=sha(xml),
                           report_format="json", **profile(report)).items():
        if manifest.get(key) != value:
            problems.append(key)
    if set(manifest["inputs"]) != set(inputs):
        problems.append("inventory")
    for name, digest in inputs.items():
        if manifest["inputs"].get(name) != digest:
            problems.append(name)
    if datetime.fromisoformat(manifest["time"]).tzinfo is None:
        problems.append("time")
    commands = manifest["commands"]
    if len(commands) != 2:
        problems.append("commands")
    active = any(not v.get("excluded") for s in report["sheets"] for v in s["violations"])
    for record, args in zip(commands, (ERC, XML)):
        if record["argv"] != ["kicad-cli", *args, root.name]:
            problems.append("arguments")
        if record["exit"] != (5 if args == ERC and active else 0):
            problems.append("exit")
    return problems
