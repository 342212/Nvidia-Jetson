"""Package only enumerated private derivatives and public engineering records."""

import os, zipfile, json, tempfile, subprocess, sys, shutil
from pathlib import Path
from contracts import A, ROOT, sha, check

o, w, p = Path(os.environ["O"]), Path(os.environ["W"]), os.environ["P"]
delivery = w / "delivery"
delivery.mkdir(exist_ok=True)
review = "engineering/reviews/D01-A_POWER_ARCHITECTURE_REVIEW.md"
public = [
    *A.glob("*.md"),
    *A.glob("*.csv"),
    A / "evidence.lock.json",
    ROOT / review,
    ROOT / "validation/D01A_acceptance_matrix.csv",
    ROOT / "validation/D01A_validation.json",
    *Path(__file__).parent.glob("*.py"),
    ROOT / "scripts/power/README.md",
    ROOT / "scripts/verification/test_d01a.py",
]
ledger = json.loads((ROOT / "validation/D01A_validation.json").read_text())
for path, digest in ledger["sha256"].items():
    check(sha(ROOT / path) == digest, path)
for f in public:
    target = o / f.resolve().relative_to(ROOT)
    target.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(f, target)
for src, dest in [
    ("POWER_DOMAIN_REGISTER", "Power-Domains"),
    ("MODULE_POWER_REQUIREMENTS", "Requirements"),
]:
    shutil.copyfile(A / (src + ".csv"), o / (p + "-" + dest + ".csv"))
shutil.copyfile(w / "suite.log", o / "regression.log")
private = """circuits.txt circuit-register.csv source-hashes.json workbook-index.csv components.csv pin-crosscheck.csv
population-review.csv population-review.txt reference-screens.json positions.csv scenarios.json sharing.csv
POWER_SEQUENCE_STATES.csv POWER_SEQUENCE_TRANSITIONS.csv POWER_TIMING_GUARDS.csv
README.md viewer-checks.json regression.log""".split()
standalone = [
    p + "-" + n
    for n in [
        "Power-Architecture.pdf",
        "Power-Tree.html",
        "Power-Domains.csv",
        "Requirements.csv",
    ]
]
files = private + standalone + [str(f.resolve().relative_to(ROOT)) for f in public]
check(len(files) == len(set(files)), "duplicate file")


def manifest(root, items):
    (root / "SHA256SUMS").write_text(
        "".join(sha(root / n) + "  " + n + "\n" for n in sorted(items))
    )
    subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=root, check=True)


manifest(o, files)
archive = p + "-Engineering.zip"
for n in standalone:
    shutil.copyfile(o / n, delivery / n)
with zipfile.ZipFile(
    delivery / archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
) as z:
    for n in sorted(files + ["SHA256SUMS"]):
        check((o / n).resolve().is_relative_to(o.resolve()), "containment")
        z.write(o / n, n)
manifest(delivery, standalone + [archive])
with tempfile.TemporaryDirectory(dir=w) as td, zipfile.ZipFile(delivery / archive) as z:
    check(
        z.testzip() is None and set(z.namelist()) == set(files + ["SHA256SUMS"]),
        "CRC or file list",
    )
    z.extractall(td)
    subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=td, check=True)
    for n in standalone:
        check(sha(Path(td) / n) == sha(delivery / n), n)
    subprocess.run(
        [sys.executable, "-B", "scripts/power/replay.py"],
        env=dict(os.environ, O=td),
        cwd=td,
        check=True,
    )
print(len(files), "verified members plus manifest", sha(delivery / archive))
