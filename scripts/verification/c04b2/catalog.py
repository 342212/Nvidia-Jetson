"""Check retained candidate sources. Metadata screening cannot authenticate a STEP."""

from pathlib import Path
import os, zipfile, json, re
from .source import digest, guard

HEIGHT = {"203456-0003": 5.5, "204843-0001": 2.5}


def screening(m):
    guard(m["mpn"] in HEIGHT, "suffix")
    guard(m["units"] == "mm", "step units")
    guard(m["height_class"] == HEIGHT[m["mpn"]], "height")
    guard(m["contacts"] == 699, "contact count")
    guard(
        set(m["datums"]) >= {"board", "A3", "end_recesses", "row_axis", "column_axis"},
        "datums",
    )
    # After normalization into front H, Molex A3 must map to NVIDIA L3.
    guard(m["a3_id"] == "L3" and m["last3_id"] == "A3" and m["det"] == 1, "orientation")
    return "METADATA_ONLY"


def inspect():
    b = Path(os.environ["B"]) / "Controlled inputs"
    log = {}
    for archive in b.glob("*.zip"):
        with zipfile.ZipFile(archive) as z:
            guard(z.testzip() is None, "archive integrity")
            log[archive.name] = [
                n
                for n in z.namelist()
                if re.search(
                    r"\.(?:stp|step|stpz|x_t|sldprt|igs|iges)$|203456|204843", n, re.I
                )
            ]
    (stp,) = b.glob("*.stp")
    guard(
        digest(stp)
        == "eda6573c8bf8d5ee32414e16eee6e923c0a20848174a1fa7307e52e2aaf756ba",
        "module identity",
    )
    head = stp.read_bytes()[:4096].decode("latin1")
    guard("ISO-10303-21" in head, "header")
    report = dict(
        archive_candidates=log,
        module=stp.name,
        module_sha256=digest(stp),
        identity="NVIDIA simplified assembly only",
        supplier_models_accepted=0,
    )
    print(report)
    (Path(os.environ["O"]) / "cad_inventory.json").write_text(
        json.dumps(report, indent=2)
    )


if __name__ == "__main__":
    inspect()
