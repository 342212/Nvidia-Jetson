"""Synthetic A06-V fixtures. No NVIDIA input or production database needed."""
import argparse
import copy
import unittest
from pathlib import Path

from independent_connector_review import compare, write_json


def fixture():
    # Deliberately asymmetric 3 x 4 grid with distinct names and two repeated grounds.
    data = {}
    for index in range(12):
        row, col = divmod(index, 3)
        k = "ABC"[col] + str(row + 1)
        name = ["GND", "VIN", "CLOCK_P", "CLOCK_N", "UART_RX", "UART_TX",
                "GND", "RESERVED", "GPIO_A", "GPIO_B", "LANE_P", "LANE_N"][index]
        pair = None
        if index in (2, 3, 10, 11):
            pair = dict(side=name[-1], lane=str(index // 10), family="synthetic",
                        direction="Input", options=[])
        data[k] = dict(position=(k, row, col), matrix=(row, col, name),
                       name=name, original=name, variant="commercial", category="POWER_INPUT"
                       if name == "VIN" else "GROUND" if name == "GND" else "TEST",
                       direction="Input", standard="CMOS", gpio=None if index < 8 else "IO" + str(index),
                       ball="die_" + k, voltage=1.2, pair=pair, strap=None, alias="EXACT",
                       reserved=index == 7, legacy="old_" + name, sources={"PIN": index + 1})
    return data


def mutations():
    expected = fixture()
    clean = copy.deepcopy(expected)
    for x in clean.values():
        x["candidate"] = "power_in" if x["name"] in ("GND", "VIN") else "input"
    if compare(expected, clean)[0]:
        raise AssertionError("positive control")
    results = []

    def run(label, field, change):
        altered = copy.deepcopy(clean)
        change(altered)
        errors = compare(expected, altered)[0]
        results.append(dict(mutation=label, expected_field=field,
                            detected=any(f == field for _, f in errors), discrepancies=len(errors)))

    def edit(label, pos, field, value):
        run(label, field, lambda d: d[pos].update({field: value}))

    def transform(mapping):
        def change(data):
            for x in data.values():
                row, col, name = x["matrix"]
                x["matrix"] = (*mapping(row, col), name)
        return change

    for name, transform_fn in [
            ("horizontal mirror", lambda r, c: (r, 2 - c)),
            ("vertical mirror", lambda r, c: (3 - r, c)),
            ("180 degree rotation", lambda r, c: (3 - r, 2 - c)),
            ("row displacement", lambda r, c: ((r + 1) % 4, c)),
            ("column displacement", lambda r, c: (r, (c + 1) % 3)),
            ("transpose", lambda r, c: (c, r))]:
        run(name, "matrix", transform(transform_fn))

    def swap(d):
        d["B2"], d["C2"] = d["C2"], d["B2"]

    run("exchanged positions", "position", swap)
    edit("duplicate replacement", "C2", "position", clean["B2"]["position"])
    run("missing ground", "inventory", lambda d: d.pop("A1"))
    run("missing supply", "inventory", lambda d: d.pop("B1"))
    run("missing populated contact", "inventory", lambda d: d.pop("C3"))
    edit("supply as signal", "B1", "category", "TEST")
    edit("supply as driver", "B1", "candidate", "power_out")
    edit("industrial power leakage", "B3", "name", "SYS_VIN_SV")
    edit("reserved to GPIO", "B3", "gpio", "IO99")
    for field, value in [("side", "N"), ("lane", "1"), ("direction", "Output")]:
        run("pair " + field, "pair", lambda d: d["C1"]["pair"].update({field: value}))
    edit("wrong input direction", "B2", "direction", "Output")
    edit("wrong voltage", "B2", "voltage", 3.3)
    edit("duplicate unique GPIO", "A4", "gpio", clean["C3"]["gpio"])
    edit("wrong UART alias", "B2", "legacy", "old_UART_TX")
    edit("wrong variant", "C3", "variant", "industrial")
    edit("missing citation", "B1", "sources", {})
    edit("package ball as position", "C2", "position", clean["C2"]["ball"])
    return dict(positive_control=True, total=len(results),
                detected=sum(r["detected"] for r in results), cases=results)


class IndependentReviewTests(unittest.TestCase):
    def test_mutations(self):
        for case in mutations()["cases"]:
            with self.subTest(case["mutation"]):
                self.assertTrue(case["detected"])

    def test_repeated_label_is_not_duplicate_id(self):
        data = fixture()
        self.assertEqual(sum(x["name"] == "GND" for x in data.values()), 2)
        self.assertNotEqual(data["A1"]["position"], data["A3"]["position"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    result = mutations()
    write_json(parser.parse_args().report, result)
    if result["detected"] != result["total"]:
        raise SystemExit("mutation survived")
