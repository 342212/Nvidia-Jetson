"""Run after the regression suite, private source checks and viewer tests."""

import json, os, re, subprocess, sys, platform
from collections import Counter
from pathlib import Path
import fitz, numpy, scipy
from contracts import A, ROOT, check, check_evidence, sha, read, requirements
import domains, sequence, examples

o, w = [Path(os.environ[k]) for k in ["O", "W"]]
v = ROOT / "validation"
p = os.environ["P"]


def run(*cmd):
    return subprocess.check_output(cmd, cwd=ROOT, text=True).strip()


check_evidence()
check(
    read(A / "MODULE_POWER_REQUIREMENTS.csv")
    == [{k: str(x) for k, x in r.items()} for r in requirements()],
    "supply projection",
)
nd = len(domains.validate(domains.domains()))
states, transitions = sequence.validate(sequence.transitions())
check(examples.unresolved()["EXT"]["input_W"] is None, "unresolved power")
for f in [
    "POWER_SEQUENCE_STATES.csv",
    "POWER_SEQUENCE_TRANSITIONS.csv",
    "POWER_TIMING_GUARDS.csv",
]:
    check(sha(A / f) == sha(o / f), f)
for f in [*A.glob("*.csv"), v / "D01A_acceptance_matrix.csv"]:
    data = read(f)
    check(data and all(None not in r and all(r.values()) for r in data), str(f))
gaps = read(A / "POWER_ENGINEERING_GAPS.csv")
matrix = read(v / "D01A_acceptance_matrix.csv")
check(
    [r["id"] for r in matrix] == list("ABCDEFGHIJKL")
    and matrix[-1]["decision"] == "FAIL",
    "decisions",
)
check(len(set(r["id"] for r in gaps)) == 15, "gaps")
pins = read(o / "pin-crosscheck.csv")
check(
    len(pins) == 5253
    and all(r["net"] == r["odb"] and r["comparison"] == "MATCH" for r in pins),
    "net comparison",
)
links = read(o / "population-review.csv")
check(len(links) == 226, "device links")
screens = json.loads((o / "reference-screens.json").read_text())
check(max(screens["falling_V"]) < 7, "loss detector")
inventory = Counter(r["commercial"] for r in read(o / "positions.csv"))
check(
    [
        inventory[k]
        for k in ("GND", "SYS_VIN_HV", "SYS_VIN_MV", "PMIC_BBATT", "RSVD", "SYS_VIN_SV")
    ]
    == [245, 39, 10, 1, 38, 0],
    "inventory",
)
replay = Path((w / "replay-path").read_text().strip()) / "evidence"
repeated = []
for f in sorted(replay.iterdir()):
    check(
        sha(f) == sha(o / f.name)
        or (
            f.suffix == ".json"
            and json.loads(f.read_text()) == json.loads((o / f.name).read_text())
        ),
        f.name,
    )
    repeated.append(f.name)
check(len(repeated) == 12, "replay")
log = (w / "suite.log").read_text()
n = int(re.search(r"Ran (\d+) tests", log)[1])
new = len(re.findall(r"\(test_d01a\.", log))
check(
    log.strip().endswith("OK")
    and len(re.findall("ok$", log, re.M)) == n
    and n - new >= 307,
    "test log",
)
guard = json.loads(
    run(
        sys.executable,
        "scripts/verification/check_preview_containment.py",
        "--guard-production",
    )
)
structure = json.loads(
    run(sys.executable, "scripts/verification/validate_kicad_structure.py")
)
check(
    guard["production_unchanged"]
    and structure["empty_board"]
    and not structure["electrical_content"],
    "production",
)
baseline = "5ad4c2ba899595dc09743224a25a1a5617274148"
run(
    "git",
    "diff",
    "--exit-code",
    baseline,
    "--",
    "hardware",
    "firmware",
    "mechanical",
    "manufacturing",
)
env = json.loads((w / "env.json").read_text())
bindings = run(
    "env",
    "PYTHONPATH=/workspace/kicad10/usr/lib/python3/dist-packages",
    "/usr/bin/python3",
    "-c",
    "import pcbnew;print(pcbnew.GetBuildVersion(),pcbnew.__file__)",
)
check(
    bindings.startswith("10.0.9")
    and "/workspace/kicad10/" in bindings
    and run("kicad-cli", "version") == "10.0.9",
    "KiCad",
)
for k, s in [("SYMBOL", "symbols"), ("FOOTPRINT", "footprints")]:
    d = Path(os.environ["KICAD10_" + k + "_DIR"])
    check(
        d == Path("/workspace/kicad10/usr/share/kicad") / s and d.is_dir(), "libraries"
    )
viewer = json.loads((o / "viewer-checks.json").read_text())
check(viewer["domains"] == nd and not viewer["requests_and_errors"], "viewer")
doc = fitz.open(o / (p + "-Power-Architecture.pdf"))
check(len(doc) == len(doc.get_toc()) == 10, "PDF scope")
for page in doc:
    check(
        "GATE 9 HOLD" in page.get_text()
        and all(page.rect.contains(fitz.Rect(*b[:4])) for b in page.get_text("blocks")),
        "page bounds",
    )
files = [
    *A.glob("*"),
    v / "D01A_acceptance_matrix.csv",
    ROOT / "engineering/reviews/D01-A_POWER_ARCHITECTURE_REVIEW.md",
    *Path(__file__).resolve().parent.glob("*.py"),
    ROOT / "scripts/verification/test_d01a.py",
]
result = dict(
    task="D01-A",
    baseline=baseline,
    status="REVIEW_REQUIRED",
    scope="Computational and documentary only",
    physical_tests=False,
    spice=False,
    release=False,
    gate8="FAIL",
    gate9="HOLD",
    environment=dict(
        os=env["os"],
        python=platform.python_version(),
        git=env["required"]["git"]["version"],
        cli=env["required"]["kicad-cli"],
        bindings=bindings,
        libraries="Activated 10.0.9 symbol and footprint directories checked",
        ngspice=env["optional"]["ngspice"]["version"],
        numpy=numpy.__version__,
        scipy=scipy.__version__,
    ),
    suite=dict(
        discovered=n,
        executed=n,
        passed=n,
        d01a=new,
        failed=0,
        errors=0,
        skipped=0,
        log_sha256=sha(w / "suite.log"),
    ),
    sources=dict(
        manifest_sha256=sha(o / "source-hashes.json"),
        controlled_entries=len(json.loads((o / "source-hashes.json").read_text())),
        replayed_files=repeated,
        ds_value_checks=15,
        workbook_rows=len(read(o / "workbook-index.csv")),
        circuit_groups=len(read(o / "circuit-register.csv")),
        device_links=len(links),
        rendered_omissions=sum(r["population"] == "DNP_CROSSED_SYMBOL" for r in links),
        export_net_matches=len(pins),
    ),
    model=dict(
        domains=nd,
        contacts=sum(inventory.values()),
        states=states,
        transitions=transitions,
        guards=len(read(A / "POWER_TIMING_GUARDS.csv")),
        contact_sensitivities=len(read(o / "sharing.csv")),
        bench_cases=len(json.loads((o / "scenarios.json").read_text())["outputs"]),
        approved_W=None,
    ),
    drawings=dict(pages=len(doc), bounds_checked=True),
    viewer=viewer,
    production=guard,
    kicad_structure=structure,
    sha256={str(f.relative_to(ROOT)): sha(f) for f in sorted(files) if f.is_file()},
)
(v / "D01A_validation.json").write_text(json.dumps(result, indent=2) + "\n")
print(result["suite"], result["model"])
