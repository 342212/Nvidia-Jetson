"""D01-C1 checkpoint 2. Reproduce private evidence, emit derived errors only."""

import argparse
from collections import Counter, defaultdict
from decimal import Context, Decimal as D, localcontext
from pathlib import Path

from . import challenge, flow, roots, storage
from .flow import require, same

CSV = "D01C1_numerical_comparison.csv"
SUMMARY = "D01C1_numerical_summary.json"
ABS = D(flow.POLICY["absolute_SI"])
REL = D(flow.POLICY["relative"])


def stats(observations):
    """Input tuples are absolute error, relative error, case ID and field."""
    n = len(observations)
    require(n > 0, "empty statistics")
    a, _, case, field = max(observations, key=lambda x: x[0])
    _, r, relcase, relfield = max(observations, key=lambda x: x[1])
    return dict(
        n=n,
        max_abs=str(a),
        max_rel=str(r),
        mean_abs=str(sum(x[0] for x in observations) / n),
        rms=str((sum(x[0] ** 2 for x in observations) / n).sqrt()),
        worst_abs_case=case,
        worst_abs_field=field,
        worst_rel_case=relcase,
        worst_rel_field=relfield,
    )


def compare(predictions, actual):
    """Numeric keys are exact identifiers. NA and UNKNOWN are distinct tokens."""
    control, data = map(flow.index, (predictions, actual))
    require(control.keys() == data.keys() and len(data) == 1068, "case coverage")
    observations = []
    units = defaultdict(list)
    rows = []
    for key in sorted(data):
        case = "/".join(key)
        x, y = data[key], control[key]
        require(set(x) == set(y) - flow.EXTRA and len(x) == 62, "schema")
        errors = []
        for k in sorted(x):
            if k in flow.KEYS + flow.META or y[k] == "NA":
                require(x[k] == y[k], (case, k, "identity"))
                continue
            a, b = roots.number(x[k]), roots.number(y[k])
            delta = abs(a - b)
            require(delta <= ABS + REL * abs(b), (case, k, "tolerance", delta))
            # No baseline-zero relative error is silently discarded.
            require(b or not delta, (case, k, "nonzero against zero"))
            rel = delta / abs(b) if b else D(0)
            observation = (delta, rel, case, k)
            errors.append(observation)
            units["ratio" if k == "eta" else k.split("_")[-1]].append(observation)
        observations.extend(errors)
        result = stats(errors)
        # Compact display only. Aggregate statistics use unrounded observations.
        for name in ("max_abs", "max_rel", "mean_abs", "rms"):
            result[name] = format(D(result[name]), ".12g") if D(result[name]) else "0"
        for name in ("worst_abs_case", "worst_rel_case"):
            del result[name]
        rows.append(
            dict(
                case_id=case,
                feed=x["feed"],
                plane=x["plane"],
                **result,
                exact=len(x) - len(errors),
                na=list(x.values()).count("NA"),
                physical_demand=x["actual_W"],
                arithmetic="PASS"
            )
        )
    require(
        len(observations) == 57384 and sum(r["na"] for r in rows) == 312,
        "applicability",
    )
    return rows, dict(
        aggregate=stats(observations),
        by_unit={u: stats(v) for u, v in units.items()},
        exact=sum(r["exact"] for r in rows),
        not_applicable=312,
        missing_required_values=0,
        actual_W_unknown=sum(r["physical_demand"] == "UNKNOWN" for r in rows),
        arithmetic_unqualified=0,
        physical_demand_unqualified=len(data),
        failures=0,
    )


def ledger():
    """Rebuild 93 scenario/tier load ledgers before feed losses."""

    def table(name):
        return flow.read(flow.BASE / (name + ".csv"))

    register = {r["id"]: r for r in table("LOAD_REGISTER")}
    cases = {r["id"]: r for r in table("OPERATING_SCENARIOS")}
    loads = {k for k, r in register.items() if r["ownership"] == "LOAD"}
    require(
        len(loads) == 54
        and all(
            register[k]["continuous_W"] == register[k]["peak_W"] == "UNKNOWN"
            for k in loads
        ),
        "demand evidence",
    )
    require(
        register["BACKUP"]["ownership"] == "INDEPENDENT"
        and register["BACKUP"]["rail"] == "RTC"
        and register["FUTURE"]["ownership"] == "RESERVE",
        "independent accounts",
    )
    matrix = defaultdict(dict)
    for r in table("SIMULTANEITY_MATRIX"):
        sid, k = r["scenario"], r["id"]
        require(k not in matrix[sid] and sid in cases and k in register, "association")
        require(
            r["unit"] == "W"
            and all(
                r[f] == register[k][f]
                for f in ("rail", "location", "ownership", "unit")
            ),
            "owner",
        )
        matrix[sid][k] = r
    out = {}
    for sid, c in cases.items():
        active = c["active"].split()
        require(
            matrix[sid].keys() == register.keys()
            and len(active) == len(set(active))
            and set(active) == loads - set(c["disabled"].split()),
            "load IDs",
        )
        for tier, eta in (("low", ".95"), ("mid", ".90"), ("high", ".85")):
            totals = defaultdict(D)
            for k, r in matrix[sid].items():
                p = roots.number(r[tier + "_W"])
                if k in active:
                    require(p > 0 and r["activation"] != "OFF", "activated load")
                    totals[r["rail"]] += p
                    totals[r["location"]] += p
                else:
                    require(
                        p == 0
                        and r["activation"]
                        == ("OFF" if k in loads else r["ownership"]),
                        "inactive allocation",
                    )
            require(
                {k for k in flow.RAILS if totals[k]} == set(c["enabled_rails"].split()),
                "enabled rails",
            )
            out[sid, tier] = (totals, D(eta), c)
    return out


def array(i, n):
    """Sum individual unequal site losses instead of using the variance formula."""
    peak = i * D("1.25") / n
    rest = (i - peak) / (n - 1)
    same(peak + rest * (n - 1), i)
    return peak, D(".03") * (peak**2 + (n - 1) * rest**2)


def balances(actual):
    groups = ledger()
    residuals = defaultdict(D)
    positive = Counter()
    for row in actual:
        t, eta, c = groups[row["scenario"], row["point"]]
        require(
            (row["case_class"], row["feed"], row["actual_W"])
            == (c["class"], c["feed"], "UNKNOWN"),
            "event",
        )

        def value(k):
            return roots.number(row[k])

        def check(k, expected):
            found = value(k)
            same(found, expected)
            residuals[k] = max(residuals[k], abs(found - expected))

        check("eta", eta)
        check("duration_s", D(c["duration_s"]))
        for name in ("carrier", "external", "module"):
            check(name + "_W", t[name])
        require(t["HV"] == 4 * t["MV"], "synthetic split")
        h, m = t["HV"] / 12, t["MV"] / 5
        check("HV_A", h)
        check("MV_A", m)
        peak, ground = array(h + m, 20)
        check("return_peak_A", peak)
        check("return_W", ground)
        extra = defaultdict(D)
        for rail, i, n in (("HV", h, 39), ("MV", m, 10)):
            peak, forward = array(i, n)
            check(rail + "_peak_A", peak)
            extra[rail] = forward + (ground * i / (h + m) if h + m else 0)
        bus = conversion = bias = D(0)
        for rail in flow.RAILS:
            p = t[rail]
            regulated = rail != "INPUT"
            now = p + extra[rail]
            heat = now * (1 - eta) / eta if regulated else D(0)
            q = D(".15") if regulated and p else D(0)
            if q:
                positive[rail] += 1
            for suffix, x in (
                ("", p),
                ("_contact", extra[rail]),
                ("_loss", heat),
                ("_bias", q),
                ("_up", now + q + heat),
            ):
                check(rail + suffix + "_W", x)
            conversion += heat
            bias += q
            bus += now + heat + q
        check("bias_W", bias)
        check("conversion_W", conversion)
        check("contact_W", sum(extra.values()))
        check("bus_W", bus)
        check("load_W", sum(t[k] for k in ("carrier", "external", "module")))
        total = sum(value(k + "_W") for k in ("load", "bias", "conversion", "contact"))
        if row["feed"] == "STORAGE":
            require(
                row["plane"] == "protected bus"
                and all(row[k] == "NA" for k in storage.ADAPTER_ONLY),
                "storage isolation",
            )
            source = value("bus_W")
        else:
            v, i = value("voltage_V"), value("current_A")
            source = v * i
            check("adapter_W", source)
            check("terminal_V", bus / i)
            check("rating_W", source * D("1.25"))
            check("margin_W", 240 - source * D("1.25"))
            check("expansion_W", 192 - source)
            path = sum(value(k + "_W") for k in flow.PATH)
            check("feed_W", path)
            total += path
        check("energy_J", source * value("duration_s"))
        same(total, source)
        residuals["source_closure_W"] = max(
            residuals["source_closure_W"], abs(source - total)
        )
    return dict(
        groups=len(groups),
        bias_occurrences=positive,
        max_residual={k: str(v) for k, v in residuals.items()},
    )


def verify(archive, candidate, destination):
    destination.mkdir()
    with localcontext(Context(prec=28)):
        flow.freeze(destination / "fresh")
        for member in ("sealed.json", "plan.json", "predictions.csv", "checks.json"):
            require(
                flow.sha(destination / "fresh" / member)
                == storage.LOCK["v2/" + member],
                "nondeterministic forecast",
            )
        matrix, predictions, actual = storage.recover(archive, candidate)
    with localcontext(Context(prec=96)):
        results, accuracy = compare(predictions, actual)
        accounts = balances(actual)
        branch = roots.audit(predictions)
        challenges = challenge.run()
        require(not challenges["unexpected"], "unexpected challenge classification")
        flow.write(destination / CSV, results)
        summary = dict(
            task="D01-C1-R2",
            qualification="PASS_WITH_RESTRICTIONS",
            physical_demand="INSUFFICIENT_EVIDENCE",
            release="DENIED",
            gate8="FAIL",
            gate9="HOLD",
            cases=len(results),
            storage_metadata_changes=len(matrix),
            absolute_SI=str(ABS),
            relative=str(REL),
            internal="1e-22 * max(1, |x|, |y|)",
            lock_sha256=flow.sha(storage.HERE / "forecast_lock.json"),
            candidate_sha256=flow.sha(candidate),
            comparison_sha256=flow.sha(destination / CSV),
            forecast_seal=storage.LOCK["v2/sealed.json"],
            accuracy=accuracy,
            balances=accounts,
            branches=branch,
            probes=roots.probes(),
            challenges=challenges,
        )
        flow.save(destination / SUMMARY, summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("archive", "candidate", "destination"):
        parser.add_argument(arg, type=Path)
    result = verify(**vars(parser.parse_args()))
    print(result["qualification"], result["cases"], "arithmetic cases only")
