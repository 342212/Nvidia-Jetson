"""C04-B2 static screening. Exact rational arithmetic until CSV serialization."""

import csv, json, os
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter
from .source import guard, register, digest

COUNT = dict(SYS_VIN_HV=39, SYS_VIN_MV=10, PMIC_BBATT=1)
STRESS = dict(SYS_VIN_HV=Q("5.4"), SYS_VIN_MV=Q(6), PMIC_BBATT=Q("0.00005"))
POLICY = "8111f2ab8955d808ef6bbdaa0250385b17421c7341706815a768ad7ea1a680c2"
PS = register()


def cap(copper, scope="pin"):
    guard(scope == "pin", "no aggregate rating")
    guard(copper in (1, 2) and type(copper) is int, "unsupported copper")
    r = PS["CU" + str(copper)]
    guard(r["units"] == "A/pin", "unit")
    return Q(r["maximum"])


def rise(copper, current, setup):
    guard(
        current == cap(copper) and copper == 1 and setup == "GGSSGG_outer_center_SS",
        "no thermal extrapolation",
    )
    return Q(PS["RISE1"]["maximum"])


def ohms(value, unit):
    guard(unit == "mΩ" and value > 0, "resistance unit or sign")
    return Q(value) / 1000


def path(current, mohm):
    guard(current >= 0, "current sign")
    R = ohms(mohm, "mΩ")
    return current * R, current * current * R


def share(group, current, n, k):
    # k is peak / equal share. Remaining n-1 carry equal portions.
    guard(group in COUNT, "no return or reserved load model")
    guard(
        type(n) is int and 1 <= n <= COUNT[group] and current >= 0,
        "effective count or current",
    )
    guard((k == 1 if n == 1 else 1 <= k < n), "invalid sharing")
    peak = Q(current) * k / n
    other = (current - peak) / (n - 1) if n > 1 else Q(0)
    guard(peak + (n - 1) * other == current and 0 <= other <= peak, "conservation")
    return peak, other


def row(group, group_a, n, k, r, cu):
    peak, other = share(group, group_a, n, k)
    v, p = path(peak, r)
    total = p + (n - 1) * path(other, r)[1]
    guard(total >= group_a**2 * ohms(r, "mΩ") / n, "minimum heat")
    return [
        group,
        COUNT[group],
        n,
        group_a,
        k,
        peak,
        other,
        r,
        v * 1000,
        p * 1000,
        total * 1000,
        cu,
        cap(cu),
        "ABOVE" if peak > cap(cu) else "AT" if peak == cap(cu) else "BELOW",
        "UNQUALIFIED",
    ]


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def inventory(b, policy):
    base = b / "Controlled inputs"
    ref = base / "reference.csv"
    mapping = base / "model/mechanical/connector/geometry/pad_number_mapping.csv"
    guard(
        digest(ref)
        == "c745f35a1a1be727ef6ab00b07afbb9bb74252be11738b3d6027407df0d4be58"
        and digest(policy) == POLICY,
        "stale source",
    )
    pins = {x["id"]: x for x in read(ref)}
    roles = {x["connector_position"]: x for x in read(policy)}
    ids = {x["nvidia_id"]: x["molex_id"] for x in read(mapping)}
    guard(
        len(pins) == len(roles) == len(ids) == 699
        and pins.keys() == roles.keys() == ids.keys(),
        "inventory",
    )
    for p, s in pins.items():
        q = roles[p]
        guard(
            s["symbol"] == q["module_signal_name"]
            and q["hardware_release"] == q["connection_eligibility"] == "DENIED",
            "contact policy",
        )
    counts = Counter(s["symbol"] for s in pins.values())
    for name, n in dict(COUNT, GND=245, RSVD=38).items():
        guard(counts[name] == n, name)
    guard(
        all(
            pins[p]["symbol"] == s
            for p, s in dict(
                J62="RSVD",
                L53="RSVD",
                D37="PMIC_BBATT",
                H40="MID1",
                K40="MID0",
                A3="PRSNT0",
                L63="PRSNT1",
            ).items()
        ),
        "exceptions",
    )
    isolation = sum(bool(v["isolation"]) for v in roles.values())
    quarantine = sum(v["pinmux_status"] == "QUARANTINED" for v in roles.values())
    guard((isolation, quarantine) == (279, 55), "restrictions")
    outer = sorted(
        [x for x in pins.values() if x["id"].startswith("L")],
        key=lambda p: int(p["x_nm"]),
    )
    guard(
        all(
            int(x["y_nm"]) == min(int(p["y_nm"]) for p in pins.values()) for x in outer
        ),
        "outer edge",
    )
    windows = []
    for i, v in enumerate(outer):
        if v["symbol"] == "SYS_VIN_MV" and outer[i + 1]["symbol"] == "SYS_VIN_MV":
            w = outer[i - 2 : i + 4]
            windows.append(
                dict(
                    positions=[x["id"] for x in w],
                    molex=[ids[x["id"]] for x in w],
                    roles=[x["symbol"] for x in w],
                )
            )
    pattern = ["GND"] * 2 + ["SYS_VIN_MV"] * 2 + ["GND"] * 2
    guard(
        len(windows) == 5
        and sum(w["roles"] == pattern for w in windows) == 4
        and windows[-1]["positions"][-1] == "L41"
        and windows[-1]["roles"][-1] == "RSVD",
        "layout",
    )
    return dict(
        windows=windows,
        counts=dict(COUNT, GND=245, RSVD=38),
        isolation=isolation,
        quarantine=quarantine,
        denied=len(pins),
        mapping_sha=digest(mapping),
        policy_sha=POLICY,
    )


def fmt(x):
    return format(float(x), ".12g") if isinstance(x, Q) else x


def create(o, b, policy):
    inv = inventory(b, policy)
    (o / "inventory.json").write_text(json.dumps(inv, indent=2))
    r0 = Q(PS["R0"]["maximum"])
    delta = {Q(PS["R" + str(j)]["maximum"]) for j in [7, 8, 9, *range(11, 18)]}
    guard(delta == {10} and r0 == 30, "LLCR limits")
    records = 0
    with (o / "ORION-X64-C04B2-Contact-Analysis.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(
            "group installed effective group_A peak_factor peak_A each_other_A assumed_mOhm peak_drop_mV peak_heat_mW sum_path_heat_mW trace_oz conditional_A_per_pin comparison operating_status scenario".split()
        )
        for g, N in COUNT.items():
            for n in sorted({N, N - 1, N - 2, N // 2} - {0, -1}, reverse=True):
                for k in ([Q(1)] if n == 1 else [Q(1), Q("1.25"), Q("1.5"), Q(2)]):
                    for frac in [Q(1, 4), Q(1, 2), Q(3, 4), Q(1)]:
                        for r in [10, 20, r0, r0 + max(delta)]:
                            for cu in [1, 2]:
                                values = row(g, STRESS[g] * frac, n, k, r, cu)
                                writer.writerow(
                                    [fmt(x) for x in values]
                                    + [
                                        (
                                            "DS7-1 stress comparison"
                                            if frac == 1
                                            else "hypothetical fraction of stress"
                                        )
                                    ]
                                )
                                records += 1
    print(records, inv["counts"])


if __name__ == "__main__":
    create(Path(os.environ["O"]), Path(os.environ["B"]), Path(os.environ["POLICY"]))
