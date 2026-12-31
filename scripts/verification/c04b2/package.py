"""Independently recompute serialized results and verify a fresh private extraction."""

from pathlib import Path
import os, csv, json, math, shutil, zipfile, tempfile
from collections import Counter
import fitz
from .source import guard, digest, ROOT, register

PREFIX = "ORION-X64-C04B2-"
EXTERNAL = [
    PREFIX + x
    for x in [
        "Qualification.pdf",
        "Supplier-Inquiry.pdf",
        "Force-Analysis.csv",
        "Contact-Analysis.csv",
    ]
]


def close(a, b):
    guard(math.isclose(float(a), float(b), rel_tol=2e-10, abs_tol=1e-15), f"{a} vs {b}")


def rows(f):
    with f.open() as h:
        data = list(csv.DictReader(h))
    guard(
        data and all(None not in v and None not in v.values() for v in data),
        "row shape",
    )
    return data


def validate(folder):
    for name, count in zip(EXTERNAL[:2], [10, 2]):
        with fitz.open(folder / name) as d:
            guard(len(d) == count and not d.is_repaired, "PDF")
            for p in d:
                guard("HOLD" in p.get_text() and len(p.get_text()) > 420, "page")
                guard(
                    all(
                        p.rect.contains(fitz.Rect(*b[:4])) for b in p.get_text("blocks")
                    ),
                    "page bounds",
                )
    force = rows(folder / EXTERNAL[2])
    guard(len(force) == 36, "force rows")
    for v in force:
        f = float(v["F_magnitude_N"])
        x, y = float(v["x_B_mm"]), float(v["y_B_mm"])
        a, b, c, d = [float(v["MEC" + str(k) + "_N"]) for k in (17, 14, 15, 16)]
        close(a + b + c + d, f)
        close(79 * (b + d), f * x)
        close(92 * (c + d), f * y)
        close(v["Mx_down_Nm"], f * (46 - y) / 1000)
        close(v["My_down_Nm"], f * (x - 39.5) / 1000)
        close(
            f,
            {
                "mate_mean_ceiling": 244.65,
                "unmate_mean_floor": 31.455,
                "what_if_100N": 100,
                "what_if_200N": 200,
            }[v["comparison"]],
        )
        guard(min(a, b, c, d) >= 0 and v["status"] == "SCENARIO_ONLY", "reaction")
    cases = rows(folder / EXTERNAL[3])
    guard(
        Counter(v["group"] for v in cases)
        == {"SYS_VIN_HV": 512, "SYS_VIN_MV": 512, "PMIC_BBATT": 32},
        "rail cases",
    )
    seen = set()
    for v in cases:
        n = int(v["effective"])
        g, i, j, r, k = [
            float(v[a])
            for a in [
                "group_A",
                "peak_A",
                "each_other_A",
                "assumed_mOhm",
                "peak_factor",
            ]
        ]
        guard(
            0 < i <= g and 0 <= j <= i and v["operating_status"] == "UNQUALIFIED",
            "rail domain",
        )
        close(i + (n - 1) * j, g)
        close(i * n, g * k)
        close(v["peak_drop_mV"], i * r)
        close(v["peak_heat_mW"], i * i * r)
        close(
            v["sum_path_heat_mW"],
            g * g * r / n * (1 + ((k - 1) ** 2 / (n - 1) if n > 1 else 0)),
        )
        limit = {"1": 0.75, "2": 1.2}[v["trace_oz"]]
        close(v["conditional_A_per_pin"], limit)
        guard(
            v["comparison"]
            == ("BELOW" if i < limit else "ABOVE" if i > limit else "AT"),
            "threshold",
        )
        seen.add((v["group"], g, n, k, r, limit))
    guard(len(seen) == len(cases), "duplicate cases")
    for key, total in [
        ("acceptance_matrix", 13),
        ("remaining_evidence", 10),
        ("manufacturer_requirements", 75),
    ]:
        rr = rows(folder / ("C04B2_" + key + ".csv"))
        guard(len(rr) == total, key)
        if key == "remaining_evidence":
            guard(
                [v["C04B1_id"] for v in rr if v["status"] != "OPEN"] == ["3"]
                and rr[2]["status"] == "PARTIALLY_RESOLVED",
                "closure",
            )


def build(folder, delivery):
    register()
    payload = EXTERNAL + [
        k + ".json"
        for k in ("inventory", "sources", "native_load", "mechanical", "cad_inventory")
    ]
    for key in ["acceptance_matrix", "remaining_evidence", "manufacturer_requirements"]:
        name = "C04B2_" + key + ".csv"
        shutil.copyfile(ROOT / "validation" / name, folder / name)
        payload.append(name)
    validate(folder)
    manifest = folder / "SHA256SUMS"
    manifest.write_text(
        "".join(f"{digest(folder/name)}  {name}\n" for name in sorted(payload))
    )
    archive = delivery / (PREFIX + "Evidence.zip")
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for name in sorted(payload + ["SHA256SUMS"]):
            z.write(folder / name, name)
    with tempfile.TemporaryDirectory(prefix="Fresh B2 audit ", dir=delivery) as temp:
        dest = Path(temp)
        with zipfile.ZipFile(archive) as z:
            guard(
                z.testzip() is None
                and set(z.namelist()) == set(payload + ["SHA256SUMS"]),
                "ZIP",
            )
            z.extractall(dest)
        guard(digest(dest / "SHA256SUMS") == digest(manifest), "manifest")
        for entry in manifest.read_text().splitlines():
            code, name = entry.split()
            guard(digest(dest / name) == code, "archive content")
        validate(dest)
    for name in EXTERNAL:
        shutil.copyfile(folder / name, delivery / name)
    (delivery / "SHA256SUMS").write_text(
        "".join(
            f"{digest(delivery/name)}  {name}\n" for name in [archive.name] + EXTERNAL
        )
    )
    print(len(payload), "payload hashes verified")


if __name__ == "__main__":
    build(Path(os.environ["O"]), Path(os.environ["W"]))
