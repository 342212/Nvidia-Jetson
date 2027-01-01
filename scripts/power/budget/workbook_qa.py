"""Exercise delivered OOXML on disposable copies. All products are private."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import tempfile

from openpyxl import load_workbook

if __package__:
    from . import workbook as w
else:
    import workbook as w

check = w.check
CASES = {
    "low_line_hot": {
        "Controls!C6": 19,
        "Controls!C7": 50,
        "Controls!C12": 0.14,
        "Controls!C24": 300,
        "Inventory!H14": 68,
        "Phases!E6": 53,
    },
    "high_line": {
        "Controls!C6": 28,
        "Controls!C21": 192,
        "Controls!C20": 0.1,
        "Controls!C24": 192,
        "Inventory!F7": 0.1,
    },
    "zero_loop": {"Controls!C12": 0, "Controls!C25": 16},
    "cleared": {"Controls!C12": None, "Controls!C29": None},
    "unknown": {"Inventory!F7": None, "Inventory!H7": "UNKNOWN", "Phases!C12": None},
    "invalid": {
        "Controls!C8": 0,
        "Controls!C9": 1.1,
        "Controls!C10": -0.1,
        "Controls!C27": 0,
        "Controls!C12": -0.01,
    },
}


def cell(book, reference):
    name, position = reference.split("!")
    return book[name][position]


def run_case(source, out, name, edits):
    # Saving through openpyxl invalidates producer caches. Each subsequent
    # conversion also uses an isolated profile forcing OOXML recalculation.
    book = load_workbook(source)
    for ref, value in edits.items():
        c = cell(book, ref)
        check(not c.protection.locked, ref)
        c.value = value
    draft = out / (name + ".xlsx")
    book.save(draft)
    print(name, "recalculating", flush=True)
    w.recalculate(draft, out / name)
    print(name, "done", flush=True)


def exercise(source, out):
    with ThreadPoolExecutor(max_workers=4) as pool:
        runs = [
            pool.submit(run_case, source, out, name, edits)
            for name, edits in CASES.items()
        ]
        for job in runs:
            job.result()
    base = load_workbook(source, data_only=True)
    run_case(
        out / "low_line_hot.xlsx",
        out,
        "restored",
        {k: cell(base, k).value for k in CASES["low_line_hot"]},
    )


def structure(source, base, restored):
    from graphlib import TopologicalSorter
    from openpyxl.formula.tokenizer import Tokenizer

    expected = (
        "Readme Summary Controls Owner Evidence Assumptions Inventory "
        "Coverage Scenarios Phases Activation Rails Connector Conversion "
        "Distribution Margins Thermal Cable Peak Ride"
    ).split()
    book = load_workbook(source)
    check(book.sheetnames == expected, "worksheet inventory")
    graph = TopologicalSorter()
    functions = set()
    unlocked, formulas = {}, 0
    for sheet in book:
        check(sheet.protection.sheet, sheet.title)
        unlocked[sheet.title] = 0
        for row in sheet:
            for c in row:
                if not c.protection.locked:
                    unlocked[sheet.title] += 1
                    check(c.data_type == "n" and c.value is not None, "editable data")
                if c.data_type != "f":
                    continue
                formulas += 1
                ref = sheet.title + "!" + c.coordinate
                cached = cell(base, ref)
                check(cached.value is not None and cached.data_type != "e", ref)
                close(cell(restored, ref).value, cached.value, ref)
                for token in Tokenizer(c.value).items:
                    if token.type == "FUNC" and token.subtype == "OPEN":
                        functions.add(token.value[:-1])
                    if token.type != "OPERAND" or token.subtype != "RANGE":
                        continue
                    tab, _, addr = token.value.rpartition("!")
                    target = book[tab] if tab else sheet
                    bounds = addr if ":" in addr else addr + ":" + addr
                    for group in target[bounds]:
                        for dep in group:
                            check(
                                dep.value is not None,
                                f"empty reference {ref}: {token.value}",
                            )
                            graph.add(ref, target.title + "!" + dep.coordinate)
    list(graph.static_order())  # Raises CycleError if any branch is circular.
    check(
        functions
        <= set(
            "IF AND MAX MIN SUM SUMIF COUNTIF LN SQRT PRODUCT NA INT ISNUMBER".split()
        ),
        functions,
    )
    inputs = {k: v for k, v in unlocked.items() if v}
    check(inputs == {"Controls": 27, "Inventory": 162, "Phases": 22}, inputs)
    # Cover every calculated total even where a number could pass baseline tests.
    for sheet, columns, last in [
        ("Summary", "DEFGHI", 36),
        ("Margins", "CEFHJ", 98),
        ("Rails", "I", 98),
        ("Conversion", "GM", 98),
        ("Distribution", "NO", 98),
        ("Thermal", "IL", 98),
        ("Ride", "IOP", 23),
        ("Peak", "GKLM", 77),
        ("Cable", "HJL", 90),
    ]:
        for col in columns:
            for i in range(6, last + 1):
                c = book[sheet][col + str(i)]
                check(c.data_type == "f" or c.value == "NA", f"{sheet}!{c.coordinate}")
    return dict(
        sheets=len(expected),
        recalculated_caches=formulas,
        functions=sorted(functions),
        editable_cells=inputs,
        cycles=0,
    )


def close(got, want, ref):
    if isinstance(want, str):
        check(got == want, f"{ref} {got} != {want}")
    else:
        check(
            isinstance(got, (float, int))
            and abs(got - want) <= w.DC_ABS + w.DC_REL * abs(want),
            f"{ref} {got} != {want}",
        )


def expected_values(name):
    if name in ("cleared", "zero_loop"):
        return dict.fromkeys(
            ["Controls!G12", "Summary!F17", "Cable!L9", "Ride!P7"], "#N/A"
        )
    if name == "invalid":
        return dict.fromkeys(
            ["Controls!G" + k for k in ("8", "9", "10", "12", "27")]
            + ["Rails!C39", "Rails!C40", "Rails!C41", "Ride!P7"],
            "#N/A",
        )
    if name == "unknown":
        return dict.fromkeys(
            [
                "Activation!F7",
                "Activation!H7",
                "Summary!D6",
                "Summary!F6",
                "Summary!F7",
            ],
            "#N/A",
        )
    low, high = name == "low_line_hot", name == "high_line"
    v, temp = (19, 50) if low else (28, 25) if high else (24, 25)
    ceiling, reserve = (192, 0.1) if high else (240, 0.25)
    hold = 300 if low else 192 if high else 240
    values = {
        "Cable!J90": ceiling / v,
        "Cable!K90": v,
        "Cable!L90": ceiling,
        "Cable!M90": 0,
        "Ride!I6": hold * 0.020,
        "Ride!P6": hold * 0.020 / (0.5 * (24**2 - 16**2)),
        "Rails!K11": 53 if low else 50,
        "Activation!F7": 0.1 if high else 0.05,
    }
    raw = [
        r
        for r in w.read(w.A / "SIMULTANEITY_MATRIX.csv")
        if r["scenario"] == "S12" and r["ownership"] == "LOAD"
    ]
    for index, tier in enumerate(w.LEVELS):
        rails = {
            k: math.fsum(float(r[tier + "_W"]) for r in raw if r["rail"] == k)
            for k in w.independent.RAILS
        }
        if low and tier == "high":
            rails["HV"] += 20
        if high and tier == "low":
            rails["INPUT"] += 0.05
        result = w.independent.oracle(
            rails,
            v,
            temp,
            [0.95, 0.90, 0.85][index],
            wire=0.14 if low else 0.04,
            reserve=reserve,
        )
        row = str(index + 39)
        for ref, key in [
            ("Rails!I", "load_W"),
            ("Connector!L", "contact_W"),
            ("Conversion!G", "conversion_W"),
            ("Conversion!M", "bus_W"),
            ("Distribution!G", "current_A"),
            ("Distribution!N", "feed_W"),
            ("Margins!E", "rating_W"),
        ]:
            values[ref + row] = result[key]
        values["Summary!" + "DEF"[index] + "17"] = result["adapter_W"]
        values["Margins!F" + row] = ceiling - result["rating_W"]
    values["Thermal!P41"] = min(
        (80 - temp) / (80 if low else 60), (99 - temp) / (80 if low else 60) - 0.77
    )
    return values


def verify(source, out, stale=None, previous=None):
    manifest = json.loads(source.with_name("workbook.json").read_text())
    check(w.digest(source) == manifest["sha256"], "candidate changed")
    for name, sha in manifest["sources"].items():
        check(w.digest(w.inventory.ROOT / name) == sha, "changed input " + name)
    base = load_workbook(source, data_only=True)
    result = dict(
        sha256=manifest["sha256"],
        software=manifest["libreoffice"],
        engine="LibreOffice, Microsoft Excel untested",
        cases={},
    )
    for name, path in [("original_stale", stale), ("previous_recalculated", previous)]:
        if path:
            observed = load_workbook(path, data_only=True)["Activation"]["F7"].value
            close(observed, 0 if name == "original_stale" else 0.05, name)
            result[name] = {"sha256": w.digest(path), "Activation!F7": observed}

    for name in [*CASES, "restored"]:
        path = out / name / (name + ".xlsx")
        book = load_workbook(path, data_only=True)
        expected = expected_values(name)
        observations = {ref: cell(book, ref).value for ref in expected}
        for ref, value in observations.items():
            close(value, expected[ref], name + " " + ref)
        errors = w.Counter(
            c.value for s in book for row in s for c in row if c.data_type == "e"
        )
        check(
            set(errors) == ({"#N/A"} if "#N/A" in expected.values() else set()), errors
        )
        result["cases"][name] = dict(
            edits=CASES.get(name, {}),
            sha256=w.digest(path),
            errors=errors,
            expected=expected,
            observed=observations,
        )
        if name == "low_line_hot":
            # Test the baseline ideal bank against the higher demand.
            available = base["Ride"]["P6"].value
            duration = 0.5 * available * (24**2 - 16**2) / book["Ride"]["B6"].value
            check(
                duration < 0.020 and book["Ride"]["P6"].value > available,
                "insufficient hold-up should be detected",
            )
            result["insufficient_hold_up"] = dict(
                ideal_F=available, duration_s=duration
            )
        if name == "restored":
            result["structure"] = structure(source, base, book)
    # Spot check the three specified service points independently of row order.
    pairs = set()
    for row in range(6, 90):
        p, v, temp = [base["Cable"][f"{k}{row}"].value for k in "BCD"]
        if temp == 25 and p in (192, 240, 300):
            amps = w.independent.feed_current(*map(w.independent.number, (p, v, 0.07)))
            close(base["Cable"][f"L{row}"].value, float(amps) * v, f"Cable!L{row}")
            pairs.add((v, p))
    check(pairs == {(v, p) for v in (19, 24, 28) for p in (192, 240, 300)}, pairs)
    result["cable_V_W_at_25C"] = sorted(pairs)
    check(w.digest(source) == result["sha256"], "baseline modified")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, help="Verified workbook beside workbook.json"
    )
    parser.add_argument("working", type=Path, help="Private output parent")
    parser.add_argument("--stale", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    out = Path(tempfile.mkdtemp(dir=args.working, prefix="xl-boundaries-"))
    print(out, flush=True)
    exercise(args.source, out)
    result = verify(args.source, out, args.stale, args.previous)
    (out / "qa.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
