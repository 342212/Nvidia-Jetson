"""REV-A heat bookkeeping. Enclosure does not include the adapter or the cable."""

import os
from pathlib import Path
from decimal import Decimal as D, localcontext
from collections import defaultdict

if __package__:
    from .model import table, write, need, num, A
else:
    from model import table, write, need, num, A


def limit(module_W, ambient_C, rise_K=0, jp=".36", target=99):
    p, t, r, j, u = map(num, (module_W, ambient_C, rise_K, jp, target))
    need(p >= 0 and 0 <= t <= 50 and r >= 0 and j >= 0 and u <= 99, "thermal condition")
    if not p:
        return "NA"
    return min((80 - t - r) / p, (u - t - r) / p - j)


def thermal(row, fan=0):
    with localcontext() as ctx:
        ctx.prec = 45
        a = row["feed"] == "ADAPTER"
        need(row["feed"] in {"ADAPTER", "STORAGE"}, "feed")
        q = lambda k: num(row[k])
        t = q("temperature_C")
        fan = num(fan)
        need(0 <= fan <= q("carrier_W"), "fan allocation")
        h = q("module_W")
        e = q("external_W")
        source = q("adapter_W") if a else q("bus_W")
        path = sum(q(k + "_W") for k in ("inlet", "protection", "board")) if a else D(0)
        converter = q("conversion_W") + q("bias_W")
        carrier = q("carrier_W") + q("contact_W") + path + converter
        enclosure = carrier + h
        cable = q("wire_W") if a else D(0)
        residual = source - (enclosure + e + cable)
        need(abs(residual) < D("1e-18"), "unbalanced heat")
        out = {
            k: row[k]
            for k in (
                "scenario",
                "point",
                "voltage_V",
                "temperature_C",
                "feed",
                "case_class",
                "duration_s",
                "adapter_W",
                "wire_W",
                "inlet_W",
                "protection_W",
                "board_W",
                "contact_W",
                "conversion_W",
                "bias_W",
                "external_W",
                "bus_W",
            )
        }
        for rail in ("AO", "HV", "MV", "IO"):
            out[rail + "_heat_W"] = q(rail + "_loss_W") + q(rail + "_bias_W")
        return out | dict(
            local_consumers_ex_fans_W=q("carrier_W") - fan,
            fan_pair_W=fan,
            module_heat_W=h,
            carrier_heat_W=carrier,
            enclosure_heat_W=enclosure,
            residual_W=residual,
            theta_K_W=(80 - t) / h if h else "NA",
            balanced_K_W=limit(h, t),
            unbalanced_K_W=limit(h, t, jp=".77"),
            inlet_C="UNKNOWN",
            actual_heat_W="UNKNOWN",
            basis="B06 T1-T4 / conditional steady equivalent only",
        )


def run(folder):
    rows = table(folder / "budget.csv")
    fans = defaultdict(D)
    for x in table(A / "SIMULTANEITY_MATRIX.csv"):
        if x["id"] in ("FAN1", "FAN2"):
            for k in ["low", "mid", "high"]:
                fans[x["scenario"], k] += num(x[k + "_W"])
    out = [thermal(z, fans[z["scenario"], z["point"]]) for z in rows]
    write(folder / "ORION-X64-D01B-Thermal-Budget.csv", out)
    sensitivity = []
    for r in out:
        if not r["module_heat_W"] or r["voltage_V"] not in ("24", "NA"):
            continue
        for rise in (0, 5, 10):
            for jp in (".36", ".77"):
                for target in (99, 97):
                    z = limit(r["module_heat_W"], r["temperature_C"], rise, jp, target)
                    sensitivity.append(
                        {
                            k: r[k]
                            for k in [
                                "scenario",
                                "point",
                                "temperature_C",
                                "module_heat_W",
                            ]
                        }
                        | dict(
                            inlet_rise_K=rise,
                            jp_K_W=jp,
                            target_C=target,
                            required_max_pa_K_W=z,
                            feasibility=(
                                "NO_POSITIVE_SOLUTION" if z <= 0 else "REQUIRES_TEST"
                            ),
                        )
                    )
    write(folder / "thermal-limits.csv", sensitivity)
    print(
        len(out),
        "balances and",
        len(sensitivity),
        "inlet checks",
        sum(r["required_max_pa_K_W"] <= 0 for r in sensitivity),
        "nonpositive limits",
    )


if __name__ == "__main__":
    run(Path(os.environ["O"]))
