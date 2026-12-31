"""Fixed-scope PS integration. No manufacturer files in Git."""

import csv, hashlib, json, os, re
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PS = "9ca9361b59aa853a5299cf73b6eb591b09bded2aff666e01c14f35605d8c6a20"
REGISTER = "21df35a4b675870e6cb73f23137b49fcf4b0febded5f91b6fb54feef33e40a60"
SERIES = {"202828", "209311", "204843", "204358", "203456", "206306"}


def guard(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def identity(sha=PS, rev="A2", series="203456"):
    guard(sha == PS, "stale source")
    guard(rev == "A2", "revision")
    guard(series in SERIES, "series")


def bounds(r):
    lo, hi, nom = (D(r[k]) if r[k] else None for k in ("minimum", "maximum", "nominal"))
    if lo is not None and hi is not None:
        guard(lo <= hi and (nom is None or lo <= nom <= hi), "bounds")


def register():
    f = ROOT / "validation/C04B2_manufacturer_requirements.csv"
    with f.open() as h:
        rows = list(csv.DictReader(h))
    items = set()
    for r in rows:
        bounds(r)
        identity(rev=r["revision"])
        if r["table"].isdigit():
            items.add(int(r["table"]))
        guard(
            r["approval_status"] == "REVIEW_REQUIRED"
            and all(r[x] for x in r if x not in ["minimum", "maximum", "nominal"]),
            "fields",
        )
    table = {r["requirement_id"].removeprefix("C04B2-"): r for r in rows}
    guard(len(rows) == len(table) == 75 and items == set(range(1, 18)), "coverage")
    guard(digest(f) == REGISTER, "ledger drift")
    return table


def inspect():
    import fitz

    i = Path(os.environ["I"])
    b = Path(os.environ["B"])
    o = Path(os.environ["O"])
    old = json.loads((b / "evidence/input-digests.json").read_text())
    for n, v in old.items():
        guard(digest(b / "Controlled inputs" / n) == v, n)
    pdf = i / "2028280001-000.pdf"
    identity(digest(pdf))
    hashes = {pdf.name: PS}
    for name in ("2034560003_sd.pdf", "2048430001_sd.pdf", "2028280001-AS-000.pdf"):
        hashes[name] = digest(i / name)
        guard(hashes[name] == old[name], name)
        with fitz.open(i / name) as doc:
            if "_sd" in name:
                guard(
                    "2028280001PS000" in re.sub(r"\s+", "", doc[0].get_text()),
                    "drawing PS",
                )
    pages = []
    with fitz.open(pdf) as doc:
        guard(
            len(doc) == 6 and not doc.is_repaired and not doc.is_encrypted,
            "PDF integrity",
        )
        for n, p in enumerate(doc, 1):
            t = re.sub(r"\s+", "", p.get_text())
            guard(
                f"A2ECNo:641902{n}of6DATE:2020/08/18" in t and "2028280001PS000" in t,
                "title",
            )
            if n == 2:
                guard(all(code in t for code in SERIES), "family")
            pages.append(hashlib.sha256(t.encode()).hexdigest())
    report = dict(
        supplied=hashes,
        prior_verified=len(old),
        sheets_text_sha256=pages,
        register=REGISTER,
        requirements=len(register()),
        currency="UNVERIFIED",
    )
    (o / "sources.json").write_text(json.dumps(report, indent=2))
    print("PS 6/6, linked drawings, prior inputs and register verified")


if __name__ == "__main__":
    inspect()
