"""Build and verify D01-B private files from the retained R2 workspace. No network."""

import csv, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import fitz
from openpyxl import load_workbook

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
s = Path(__file__).resolve().parent
root = s.parents[2]
w, o, x = [Path(os.environ[k]).resolve() for k in "WOX"]
assert not x.is_relative_to(root)
stage = Path(tempfile.mkdtemp(prefix="package-", dir=x))
print(stage, flush=True)
delivery = stage / "delivery"
delivery.mkdir()
prefix = "ORION-X64-D01B-"
sim = prefix + "Simulation.zip"
report = prefix + "Power-Budget.pdf"
book = prefix + "Power-Budget.xlsx"
viewer = prefix + "Power-Explorer.html"
sc = prefix + "Scenarios.csv"
heat = prefix + "Thermal-Budget.csv"
evidence = prefix + "Evidence.zip"
ledger = "SHA256SUMS"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def js(p):
    return json.loads(p.read_text())


def manifest(files):
    return "".join(f"{digest(p)}  {name}\n" for name, p in sorted(files.items()))


def shipped():
    for src in (
        x / "book" / book,
        x / "browser" / viewer,
        x / "art" / report,
        w / "r1sim" / sim,
        o / heat,
    ):
        shutil.copyfile(src, delivery / src.name)
    assert (
        digest(delivery / sim)
        == "a88d71bd11c72925d4d181b6ce92ca57b5bc3777cd59c5452bde8003a3f5c64b"
    )
    assert (
        digest(delivery / book)
        == js(x / "xl/qa.json")["sha256"]
        == js(x / "book/workbook.json")["sha256"]
    )
    assert digest(delivery / viewer) == js(x / "browser/explorer.json")["viewer_sha256"]
    assert digest(delivery / heat) == digest(w / "cp7" / heat)
    assert digest(o / "budget.csv") == digest(w / "cp4/budget.csv")
    defs = {
        r["id"]: r
        for r in read(root / "engineering/power/budget/OPERATING_SCENARIOS.csv")
    }
    data = read(o / "budget.csv")
    for r in data:
        meta = defs[r["scenario"]]
        assert meta["feed"] == r["feed"] and r["case_class"] == meta["class"]
        for k in (
            "title",
            "state",
            "mode",
            "path",
            "events",
            "dependencies",
            "actual_duration_s",
            "enabled_rails",
            "active",
            "disabled",
            "completeness",
            "gaps",
            "source",
            "revision",
            "section",
            "classification",
            "verification",
        ):
            assert k not in r
            r[k] = meta[k]
    with (delivery / sc).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    assert len(data) == 1068 and len(defs) == 31
    return {k: delivery / k for k in (sim, book, report, viewer, sc, heat)}


def inputs(public):
    files = dict(public)
    registry = read(root / "engineering/requirements/database/subsystem_registry.csv")
    assert len(registry) == 41
    for r in registry:
        name = r["schematic_filename"]
        sheet = root / name
        assert name.startswith("hardware/kicad/sheets/") and name.endswith(".kicad_sch")
        assert r["implementation_status"] == "UNIMPLEMENTED"
        assert r["schematic_uuid"] in sheet.read_text()
        assert not any(
            t in sheet.read_text()
            for t in ("(symbol ", "(wire ", "(wire\n", "(symbol\n")
        )
        files[name] = sheet
    for pattern in [
        "scripts/power/budget/*.py",
        "scripts/power/budget/explorer.html",
        "scripts/power/budget/README.md",
        "scripts/power/flow.py",
        "scripts/verification/test_d01b*.py",
        "engineering/power/budget/*.csv",
        "engineering/power/budget/*.md",
        "engineering/power/POWER_DOMAIN_REGISTER.csv",
        "engineering/power/POWER_SEQUENCE_*.csv",
        "engineering/power/POWER_ENGINEERING_GAPS.csv",
        "engineering/requirements/database/subsystem_registry.csv",
        "engineering/reviews/D01-B_INDEPENDENT_VERIFICATION.md",
        "validation/D01B_defects.csv",
        "validation/D01B_remaining_evidence.csv",
        "validation/D01B_validation.json",
    ]:
        paths = list(root.glob(pattern))
        assert paths, pattern
        for p in paths:
            files[p.relative_to(root).as_posix()] = p
    for p in (w / "audit").rglob("*"):
        if p.is_file() and p.suffix in {".py", ".sha", ".json", ".log", ".txt"}:
            files[p.relative_to(w).as_posix()] = p
    for (
        k
    ) in "budget budgets contacts drivers feed landing roots sensitivity startup thermal-limits thresholds".split():
        files["evidence/" + k + ".csv"] = o / (k + ".csv")
    for k in (
        "thermal-exceptions.csv",
        "findings.json",
        "full.log",
        "env.json",
        "book/workbook.json",
        "browser/explorer.json",
        "browser/expected.json",
        "browser/screen.png",
        "xl/qa.json",
        "xl/precheck.json",
    ):
        files["checks/" + Path(k).name] = x / k
    for p in (x / "xl").glob("workbook-*/checks-*.json"):
        files["checks/" + p.name] = p
    files["START-HERE.md"] = s / "README.md"
    assert all(p.is_file() and not p.is_symlink() for p in files.values())
    assert {n for n in files if n.endswith((".pdf", ".xlsx", ".zip", ".png"))} == {
        book,
        report,
        sim,
        "checks/screen.png",
    }
    return files


def verify(folder, path):
    names = set()
    for entry in path.read_text().splitlines():
        sha, name = entry.split("  ", 1)
        p = (folder / name).resolve()
        assert p.is_relative_to(folder) and p not in names and digest(p) == sha, (
            path,
            name,
        )
        names.add(p)
    return {str(p.relative_to(folder)) for p in names}


def extract(src, dest):
    dest.mkdir()
    with ZipFile(src) as z:
        names = set(z.namelist())
        assert len(names) == len(z.namelist()) and z.testzip() is None
        assert all((dest / n).resolve().is_relative_to(dest) for n in names)
        z.extractall(dest)
    assert names == verify(dest, dest / ledger) | {ledger}
    return names


def run():
    public = shipped()
    payload = inputs(public)
    with ZipFile(delivery / evidence, "x", compression=ZIP_DEFLATED) as z:
        for n, p in sorted(payload.items()):
            z.write(p, n)
        z.writestr(ledger, manifest(payload))
    public[evidence] = delivery / evidence
    (delivery / ledger).write_text(manifest(public))
    assert verify(delivery, delivery / ledger) == set(public)
    ev = stage / "evidence"
    sa = stage / "simulation"
    entries = extract(delivery / evidence, ev)
    assert entries == set(payload) | {ledger}
    assert all(digest(p) == digest(ev / k) for k, p in payload.items())
    for k, p in public.items():
        if k != evidence:
            assert digest(p) == digest(ev / k)
    members = extract(delivery / sim, sa)
    old = verify(sa, sa / "ORIGINAL.SHA256SUMS")
    assert len(members) == 85 and old == {
        k
        for k in members
        if not k.startswith("R1/") and k not in [ledger, "ORIGINAL.SHA256SUMS"]
    }
    assert digest(sa / "R1/Transient-Plates.pdf") == digest(
        w / "r1sim/Transient-Plates.pdf"
    )
    hashes = {}
    for p in sorted((ev / "audit").rglob("*.sha")):
        folder = p.parent / "r1" if p.name == "r1.sha" else p.parent
        hashes[str(p.relative_to(ev))] = len(verify(folder, p))
    for k, sha in js(ev / "checks/workbook.json")["sources"].items():
        assert digest(ev / k) == sha
    assert (
        digest(ev / "checks/expected.json")
        == js(ev / "checks/explorer.json")["expectations"]
    )
    with fitz.open(ev / report) as doc, fitz.open(
        sa / "R1/Transient-Plates.pdf"
    ) as extra:
        assert len(doc) == len(doc.get_toc()) == 18
        assert all(page.get_text().strip() and len(page.get_drawings()) for page in doc)
        for j in range(2):
            assert doc[j + 16].get_text() == extra[j].get_text()
    baseline = load_workbook(ev / book, data_only=True)
    formulas = load_workbook(ev / book)
    assert len(baseline.sheetnames) == 20 and formulas.sheetnames == baseline.sheetnames
    count = 0
    for sheet in formulas:
        for row in sheet:
            for cell in row:
                if cell.data_type == "f":
                    cached = baseline[sheet.title][cell.coordinate]
                    assert cached.value is not None and cached.data_type != "e"
                    count += 1
    assert (
        count == 10816
        and abs(baseline["Summary"]["F17"].value - 243.032570566832) < 1e-8
    )
    assert baseline["Activation"]["F7"].value == 0.05

    def keys(file):
        rows = read(ev / file)
        pairs = {
            tuple(r[k] for k in ("scenario", "point", "voltage_V", "temperature_C"))
            for r in rows
        }
        assert len(rows) == len(pairs) == 1068
        return pairs

    assert keys(sc) == keys(heat)
    env = dict(os.environ, O=str(ev), W=str(stage), PYTHONDONTWRITEBYTECODE="1")
    subprocess.run(
        [sys.executable, "scripts/power/budget/check_explorer.py"],
        cwd=ev,
        env=env,
        check=True,
    )
    check = js(next(stage.glob("explorer-*/explorer.json")))
    assert check == js(ev / "checks/explorer.json")
    with (stage / "retests.log").open("w") as log:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "unittest",
                "discover",
                "-s",
                "scripts/verification",
                "-p",
                "test_d01b*.py",
            ],
            cwd=ev,
            env=env,
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
    assert "Ran 83 tests" in (stage / "retests.log").read_text()
    assert verify(ev, ev / ledger) == entries - {ledger}
    result = dict(
        extracted_regressions=83,
        outer={k: digest(v) for k, v in public.items()},
        evidence_members=len(entries),
        simulation_members=len(members),
        original_verified=len(old),
        ledgers=hashes,
        verified_caches=count,
        matched_keys=1068,
        viewer=check,
        pdf_pages=18,
    )
    (stage / "package-check.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Validated", len(entries), len(members), stage)


if __name__ == "__main__":
    run()
