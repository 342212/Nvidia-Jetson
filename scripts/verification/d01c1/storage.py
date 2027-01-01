"""Reconcile the preserved pre- and post-review forecasts without editing either."""

import argparse
import json
from collections import Counter
from decimal import Context, Decimal as D, localcontext
from itertools import product
from pathlib import Path

from . import flow
from .flow import require, sha

HERE = Path(__file__).parent
LOCK = json.loads((HERE / "forecast_lock.json").read_text())
STORAGE = set(
    product(("S19", "S20"), ("low", "mid", "high"), ("NA",), ("0", "25", "40", "50"))
)
ADAPTER_ONLY = set(
    """voltage_V current_A terminal_V low_branch_V adapter_W rating_W
    margin_W expansion_W feed_W wire_W inlet_W protection_W board_W""".split()
)
FORECAST_ONLY_NA = {"low_branch_A", "fold_W", "protected_bus_V"} | {
    node + unit for node in flow.CUTS[:-1] for unit in ("_V", "_W")
}


def verify_inputs(folder, candidate):
    """Check against the pre-recovery snapshot, not just self-declared digests."""
    implementation = HERE / "flow.py"
    for k, digest in LOCK.items():
        path = {"candidate": candidate, "implementation": implementation}.get(
            k, folder / k
        )
        require(sha(path) == digest, f"untrusted file {k}")
    for name, digest in flow.SOURCES.items():
        require(sha(flow.BASE / (name + ".csv")) == digest, f"input drift {name}")
    old = (folder / "v1/flow.py").read_bytes()
    token = b'd["plane"] = "bus"'
    require(
        old.count(token) == 1
        and old.replace(token, b'd["plane"] = "protected bus"')
        == implementation.read_bytes(),
        "non-label implementation change",
    )
    for version, source in (("frozen", "v1/flow.py"), ("v2", "implementation")):
        seal = json.loads((folder / version / "sealed.json").read_text())
        require(
            seal
            == {
                n: LOCK[version + "/" + n]
                for n in ("checks.json", "predictions.csv", "plan.json")
            },
            "seal members",
        )
        require(
            json.loads((folder / version / "plan.json").read_text())
            == dict(
                inputs=flow.SOURCES, policy=flow.POLICY, implementation=LOCK[source]
            ),
            "method or tolerance drift",
        )


def reconcile(before, after, actual):
    old, new, data = map(flow.index, (before, after, actual))
    require(len(old) == 1068 and old.keys() == new.keys() == data.keys(), "case set")
    changes = []
    for key, a in sorted(old.items()):
        b, c = new[key], data[key]
        require(a.keys() == b.keys() and set(a) == set(c) | flow.EXTRA, "schema")
        delta = {k for k in a if a[k] != b[k]}
        if key not in STORAGE:
            require(not delta and a["feed"] == "ADAPTER", "adapter change")
            continue
        require(
            delta == {"plane"}
            and a["plane"] == "bus"
            and b["plane"] == c["plane"] == "protected bus",
            "unexpected delta",
        )
        sid, tier, _, temp = key
        for row, missing in ((b, ADAPTER_ONLY | FORECAST_ONLY_NA), (c, ADAPTER_ONLY)):
            require(
                {k for k, v in row.items() if v == "NA"} == missing,
                "storage availability",
            )
            require(
                row["feed"] == "STORAGE"
                and row["case_class"] == "B"
                and row["actual_W"] == "UNKNOWN",
                "storage class",
            )
            with localcontext() as ctx:
                ctx.prec = 80
                bus = D(row["bus_W"])
                require(bus > 0 and D(row["duration_s"]) == D(".020"), "interval")
                flow.same(D(row["energy_J"]), bus * D(".020"))
                exports = D(row["external_W"])
                require(
                    exports > 0 if sid == "S19" else exports == 0, "export activation"
                )
        require(b["bus_W"] == b["protected_bus_W"], "incorrect bus")
        changes.append(
            dict(
                case_id="/".join(key),
                state="LOSS" if sid == "S19" else "BROWN",
                original_field="plane",
                original_value=a["plane"],
                revised_value=b["plane"],
                numerical_difference="0",
                classification="REFERENCE_PLANE_METADATA",
                root_cause="Noncanonical shorthand in v1 storage branch",
                engineering_consequence="Ambiguous energy location only",
                correction="Name protected bus in reviewer forecast",
                verification_result="PASS",
            )
        )
    require(len(changes) == len(STORAGE), "storage coverage")
    return changes


def recover(folder, candidate):
    verify_inputs(folder, candidate)
    before, after, actual = [
        flow.read(p)
        for p in (
            folder / "frozen/predictions.csv",
            folder / "v2/predictions.csv",
            candidate,
        )
    ]
    matrix = reconcile(before, after, actual)
    for rows, name, version in (
        (before, "compared", "frozen"),
        (after, "v2compare", "v2"),
    ):
        # Historical JSON serializes tuple keys as arrays and uses 28-digit deltas.
        with localcontext(Context(prec=28)):
            observed = json.loads(json.dumps(flow.audit(rows, actual)))
        observed.update(candidate=sha(candidate), seal=LOCK[version + "/sealed.json"])
        saved = json.loads((folder / name / "comparison.json").read_text())
        require(observed == saved, "comparison replay")
        expected = (
            [(k, "plane", "bus", "protected bus") for k in STORAGE]
            if name == "compared"
            else []
        )
        differences = [
            (tuple(d["key"]), d["field"], d["expected"], d["got"])
            for d in observed["discrepancies"]
        ]
        require(Counter(differences) == Counter(expected), "unexpected discrepancy")
        if expected:
            # v1/delta.json has no tier, voltage or temperature. Check multiplicity only.
            short = json.loads((folder / "v1/delta.json").read_text())
            require(
                Counter(map(tuple, short))
                == Counter((k[0], *rest) for k, *rest in expected),
                "short log",
            )
    return matrix, after, actual


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("archive", "candidate", "output"):
        cli.add_argument(arg, type=Path)
    args = cli.parse_args()
    report, _, _ = recover(args.archive, args.candidate)
    flow.write(args.output, report)
    print("24 storage plane labels reconciled. No numerical changes.")
