"""Assemble a restricted delivery and verify the packed bytes and report."""

import os, csv, json, hashlib, zipfile, shutil, tempfile, re
from pathlib import Path
import fitz
from .verify import verify


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(w, o):
    text = (w / "suite.log").read_text()
    count = int(re.search(r"Ran (\d+) tests", text)[1])
    assert text.rstrip().endswith("\nOK") and text.count(" ... ok\n") == count
    (o / "regression.json").write_text(
        json.dumps(
            dict(
                passed=count,
                skipped=0,
                failed=0,
                log_sha256=digest(w / "suite.log"),
                tests=[
                    s.split(" (")[0] for s in text.splitlines() if s.endswith(" ... ok")
                ],
            ),
            indent=1,
        )
    )
    for csv_file in Path("validation").glob("C04B3_*.csv"):
        shutil.copyfile(csv_file, o / csv_file.name)
    inv = json.loads((o / "inventory.json").read_text())["files"]
    land = json.loads((o / "lands.json").read_text())
    with (o / "source-control.csv").open("w", newline="") as f:
        q = csv.writer(f, lineterminator="\n")
        q.writerow(
            [
                "file",
                "sha256",
                "part",
                "revision",
                "origin",
                "unit",
                "representation",
                "limitations",
                "use",
            ]
        )
        for filename, part, rev, unit, rep, quality, use in [
            (
                "198369027-659-2034560003.zip",
                "203456-0003",
                "catalogue v1.0.4",
                "mm",
                "TraceParts ZIP",
                "not a supplier release",
                "identity",
            ),
            (
                "2034560003.stp",
                "203456-0003",
                "catalogue v1.0.4",
                "mm",
                "AP242 solid",
                "1e-6 exchange uncertainty, 314 balls",
                "free carrier inspection",
            ),
            (
                "2034560003_sd.pdf",
                "203456-0003",
                "PSD 000 A7",
                "mm",
                "static drawing",
                "drawing tolerances only",
                "comparison sheets 1 and 2",
            ),
            (
                "2048430001_sd.pdf",
                "204843-0001",
                "PSD 000 A4",
                "mm",
                "static drawing",
                "candidate only",
                "comparison sheets 1 and 2",
            ),
            (
                "2028280001-000.pdf",
                "Mirror Mezz",
                "PS 000 A2",
                "mixed",
                "static specification",
                "family scope",
                "test evidence limits",
            ),
            (
                "2028280001-AS-000.pdf",
                "Mirror Mezz",
                "AS 000 A3",
                "mixed",
                "static application specification",
                "no installed limits",
                "conditional band",
            ),
            (
                "2043581506EE-000.pdf",
                "204358 family",
                "EE A",
                "mixed",
                "static electrical report",
                "11 mm analytical model",
                "excluded",
            ),
            (
                "p3701-sku0-simplified.stp",
                "080-1502-000_4",
                "SKU0",
                "mm",
                "simplified STEP",
                "unknown production equivalence",
                "moving reference",
            ),
            (
                "ORION-X64-C04A-Mechanical-Inspection.FCStd",
                "P3701 SKU0",
                "C04-A",
                "mm",
                "parametric native assembly",
                "provisional separation",
                "master",
            ),
            (
                "reference.csv",
                "J3",
                "C03-D via C04-B1",
                "nm",
                "reference ledger",
                "inspection only",
                "carrier datum",
            ),
            (
                "pad_geometry.csv",
                "J3",
                "C03-B",
                "nm",
                "mathematical model",
                "ideal centers",
                "cross-check",
            ),
            (
                "P3737_A05_ValorODB_database.zip",
                "P3737",
                "A05",
                "mm",
                "ODB++",
                "coincident drills",
                "investigation",
            ),
            (
                "P3737_A05_Gerber_files.zip",
                "P3737",
                "A05",
                "mm",
                "Gerber and NC",
                "no unique hole",
                "chart review",
            ),
        ]:
            item = inv[filename]
            q.writerow(
                [
                    filename,
                    item["sha256"],
                    part,
                    rev,
                    item["origin"],
                    unit,
                    rep,
                    quality,
                    use,
                ]
            )
        q.writerow(
            [
                land["footprint"],
                land["sha256"],
                "J3",
                "C03-C",
                "C04-B1 retained",
                "mm",
                "KiCad native",
                "ideal data",
                "read-only comparison",
            ]
        )
        for p, part, rep in [
            (w / "module.json", "SKU0", "C04-A tessellation"),
            (w / "connector.npz", "203456-0003", "OCCT tessellation"),
        ]:
            q.writerow(
                [
                    p.name,
                    digest(p),
                    part,
                    "derived",
                    "local",
                    "mm",
                    rep,
                    "display resolution",
                    "visuals only",
                ]
            )
        for n in ["2034560003.pdf", "2043581506SP-000.zip"]:
            q.writerow(
                [
                    n,
                    "",
                    "uninspected",
                    "",
                    "unavailable",
                    "",
                    "unknown",
                    "no bytes",
                    "excluded",
                ]
            )
    print(verify(o))


def pack(w, o):
    print(verify(o))
    p = os.environ["P"]
    with fitz.open(next(o.glob("*.pdf"))) as pdf:
        assert len(pdf) == 9 and all(
            "\x00" not in page.get_text()
            and "\ufffd" not in page.get_text()
            and "GATE 9 HOLD" in page.get_text()
            for page in pdf
        )
    with (o / "C04B3_acceptance_matrix.csv").open() as f:
        assert [v["id"] for v in csv.DictReader(f)] == list("ABCDEFGHIJK")
    keep = {".csv", ".json", ".png", ".FCStd", ".pdf", ".md"}

    def manifest(folder):
        rows = [
            f"{digest(path)}  {path.name}\n"
            for path in sorted(folder.iterdir())
            if path.name != "SHA256SUMS"
        ]
        (folder / "SHA256SUMS").write_text("".join(rows))

    assert all(path.suffix in keep or path.name == "SHA256SUMS" for path in o.iterdir())
    manifest(o)
    dest = w / "delivery"
    dest.mkdir(exist_ok=False)
    for src in o.glob(p + "-*"):
        shutil.copyfile(src, dest / src.name)
    archive = dest / (p + "-Evidence.zip")
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(o.iterdir()):
            z.write(path, path.name)
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory(dir=w) as tmp:
        assert z.testzip() is None and set(z.namelist()) == {
            v.name for v in o.iterdir()
        }
        for name in z.namelist():
            assert z.read(name) == (o / name).read_bytes()
            (Path(tmp) / name).write_bytes(z.read(name))
        print(verify(Path(tmp)))
    manifest(dest)
    print(len(list(o.iterdir())), digest(archive))


if __name__ == "__main__":
    import sys

    {"prepare": prepare, "pack": pack}[sys.argv[1]](
        Path(os.environ["W"]), Path(os.environ["O"])
    )
