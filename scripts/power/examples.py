"""Synthetic SI examples only. No default values for any real ORION load."""

from flow import solve, contact, sensitivity as s, Band
from contracts import write, check
from domains import domains, validate
from pathlib import Path
from fractions import Fraction as F
import json, os


def example():
    return [
        dict(id="bench", kind="source", voltage=s(10, "V"), limit=s(2, "A")),
        dict(id="alternate", kind="source", voltage=s(10, "V")),
        dict(
            id="stage",
            kind="converter",
            parents=["bench", "alternate"],
            voltage=s(5, "V"),
            eta=s([80, 90], "%"),
            iq_policy="SEPARATE",
            iq=s(10, "mA"),
        ),
        dict(
            id="cable",
            kind="series",
            parents=["stage"],
            voltage=s("4.9", "V"),
            resistance=s(100, "mohm"),
        ),
        dict(
            id="device",
            kind="load",
            consumer="test load",
            parents=["cable"],
            voltage=s("4.9", "V"),
            current=s(1, "A"),
        ),
        dict(
            id="pulse",
            kind="load",
            consumer="pulse",
            parents=["stage"],
            voltage=s(5, "V"),
            current=s(0, "A"),
            delta=s(1, "A"),
            duration=s(2, "ms"),
            states=["PULSE"],
        ),
        dict(
            id="storage",
            kind="load",
            consumer="test capacitor",
            parents=["stage"],
            voltage=s(5, "V"),
            current=s(0, "A"),
            cap=s(100, "uF"),
            charge_time=s(10, "ms"),
            states=["START"],
        ),
    ]


def unresolved():
    # Every conversion, wiring budget and consumer is unresolved. No genuine budget is calculated.
    rows = domains()
    validate(rows)
    out = []
    for row in rows:
        k = row["id"]
        p = row["source"]
        root = p in ["CELL", "EXTERNAL"]
        node = dict(
            id=k, kind="source" if root else "converter", parents=[] if root else [p]
        )
        if not root:
            node.update(iq_policy="SEPARATE")
        out.append(node)
        if k not in ["MODULE", "BUS", "IO", "PROTECT"]:
            out.append(
                dict(id=k + "_L", kind="load", consumer=row["consumer"], parents=[k])
            )
    return solve(out, "UNRESOLVED", mode="VERIFIED")


def run(o):
    outputs = {}
    for state in ("START", "RUN", "PULSE"):
        r = solve(example(), state, {"stage": "bench"})
        outputs[state] = {
            k: {n: b.values() if isinstance(b, Band) else b for n, b in row.items()}
            for k, row in r.items()
        }
        check(r["cable"]["loss_W"].lo == F(1, 10), "series")
    assert (
        unresolved()["EXT"]["input_W"] is None
        and unresolved()["RTC"]["input_W"] is None
    )
    (o / "scenarios.json").write_text(
        json.dumps(
            dict(
                basis="SENSITIVITY ONLY / unrelated bench fixture",
                input=example(),
                selected={"stage": "bench"},
                outputs=outputs,
                commercial_W=None,
            ),
            indent=1,
        )
    )
    cases = []
    for rail, amps, counts in [
        ("EL005", "5.4", [39, 30, 19]),
        ("EL006", "6", [10, 9, 8, 5]),
        ("RETURN_FIXTURE", "1", [1, 4, 16, 32]),
    ]:
        for n in counts:
            for k in ["1", "1.25", "1.5"] if n > 1 else ["1"]:
                for r in [10, 20, 30, 40]:
                    result = contact(amps, n, k, F(r, 1000))
                    cases.append(
                        dict(
                            basis="SENSITIVITY_NO_RATING",
                            case=rail,
                            comparison_A=amps,
                            n=n,
                            k=k,
                            mohm=r,
                            **{i: float(v) for i, v in result.items()}
                        )
                    )
    write(o / "sharing.csv", cases)
    print(len(cases), "stress and return comparisons")


if __name__ == "__main__":
    run(Path(os.environ["O"]))
