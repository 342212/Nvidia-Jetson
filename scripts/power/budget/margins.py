"""Adapter-plane thresholds, single-factor sensitivities, ranking and rectangular event energy."""

from model import *

o = Path(os.environ["O"])
rows = table(o / "budget.csv")
points = []
for v in VOLTS:
    for p in POINTS:
        for candidate in [240, 300, 360, 480]:
            current = D(p) / v
            points.append(
                dict(
                    plane="adapter",
                    voltage_V=v,
                    point_W=p,
                    current_A=current,
                    required_W=p * D("1.25"),
                    candidate_W=candidate,
                    margin_W=candidate - p * D("1.25"),
                    available_W=D(candidate) / D("1.25") - p,
                )
            )
write(o / "thresholds.csv", points)
out = []
priority = []
energy = []
for c, m, loads in inputs():
    case = c["id"]
    if case not in ("S12", "S13"):
        continue
    base, _ = aggregate(m, loads, "mid")
    ref = solve(base)["adapter_W"]

    def test(j, x, **options):
        s = solve(x, **options)
        out.append(
            dict(
                scenario=case,
                factor=j,
                reference_W=ref,
                adapter_W=s["adapter_W"],
                delta_W=s["adapter_W"] - ref,
                required_W=s["rating_W"],
            )
        )

    for k in m:
        if loads[k]["ownership"] != "LOAD" or m[k]["activation"] == "OFF":
            continue
        r = m[k]["rail"]
        for level in ("low", "high"):
            a = base.copy()
            a[r] += num(m[k][level + "_W"]) - num(m[k]["mid_W"])
            test(k + "_" + level, a)
        priority.append(
            dict(
                scenario=case,
                id=k,
                group=loads[k]["group"],
                **{k: mval for k, mval in m[k].items() if k.endswith("_W")},
            )
        )
    for key, vals in [
        ("v", VOLTS),
        ("eta", [0.85, 0.95]),
        ("temp", TEMPS),
        ("wire", [0.02, 0.08]),
        ("rc", [0.01, 0.04]),
        ("k", [1, 1.5]),
    ]:
        for v in vals:
            test(f"{key}_{v}", base, **{key: v})
    # Fixed total 50 W, hypothetical 90:10 and 70:30 splits. Check contact variation.
    for hv in [35, 45]:
        test("split_HV_W_" + str(hv), base | {"HV": D(hv), "MV": D(50 - hv)})
write(o / "drivers.csv", priority)
write(o / "sensitivity.csv", out)
for v in VOLTS:
    for t in TEMPS:
        for level in LEVELS:
            r = [
                x
                for x in rows
                if x["scenario"] in ("S02", "S03", "S04")
                and x["voltage_V"] == str(v)
                and int(x["temperature_C"]) == t
                and x["point"] == level
            ]
            need(len(r) == 3, "startup")
            energy.append(
                dict(
                    voltage_V=v,
                    temperature_C=t,
                    point=level,
                    duration_s=sum(num(x["duration_s"]) for x in r),
                    startup_proxy_J=sum(num(x["energy_J"]) for x in r),
                    inrush_A="UNKNOWN",
                    capacitor_J="UNKNOWN",
                    basis="Sequential S02 + S03 + S04 rectangles. Not measured startup energy",
                )
            )
write(o / "startup.csv", energy)
for case in ["S12", "S13"]:
    a = [z for z in out if z["scenario"] == case]
    print(
        case,
        [
            (x["factor"], round(x["delta_W"], 3))
            for x in sorted(a, key=lambda z: -abs(z["delta_W"]))[:6]
        ],
    )
