"""D01-B CP6. Illustrative single-bus bridge, no component models.

Use a new output directory. Inputs and limitations in TRANSIENT_INPUTS.csv
and TRANSIENTS.md. Analytical SI calculations keep the native binary64 values.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED


def require(condition, label):
    if not condition:
        raise ValueError(label)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def export(path, rows):
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def hold(
    delivered_W,
    duration_s,
    initial_open_V,
    terminal_floor_V,
    eta=1.0,
    esr_ohm=0.0,
    available=1.0,
):
    """Solve C for a fixed output demand and fixed efficiency, high V branch."""
    require(
        all(
            math.isfinite(v) and v > 0
            for v in (
                delivered_W,
                duration_s,
                initial_open_V,
                terminal_floor_V,
                eta,
                available,
            )
        ),
        "positive SI inputs",
    )
    require(0 <= esr_ohm < math.inf and eta <= 1 and available <= 1, "loss model")
    p = delivered_W / eta
    rp = p * esr_ohm
    x0, y1 = initial_open_V, terminal_floor_V
    require(y1 > math.sqrt(rp) and x0 > y1 + rp / y1, "no usable discharge interval")
    y0 = (x0 + math.sqrt(x0 * x0 - 4 * rp)) / 2
    x1 = y1 + rp / y1
    joules_per_F = (y0 - y1) * (y0 + y1) / 2 - rp * math.log1p((y0 - y1) / y1)
    require(joules_per_F > 0, "energy window")
    c = p * duration_s / joules_per_F
    # ∫I²R dt = C rp ∫(1/y - rp/y³) dy, evaluated from y1 to y0.
    heat = c * rp * (math.log1p((y0 - y1) / y1) - rp / 2 * (1 / y1**2 - 1 / y0**2))
    require(
        heat >= 0
        and math.isclose(
            (x0 - x1) * (x0 + x1) * c / 2,
            p * duration_s + heat,
            rel_tol=1e-10,
            abs_tol=1e-12,
        ),
        "storage energy",
    )
    return dict(
        delivered_W=delivered_W,
        duration_s=duration_s,
        initial_open_V=x0,
        terminal_floor_V=y1,
        eta=eta,
        esr_ohm=esr_ohm,
        available=available,
        delivered_J=delivered_W * duration_s,
        terminal_J=p * duration_s,
        initial_terminal_V=y0,
        final_open_V=x1,
        nominal_F=c / available,
        effective_F=c,
        dissipated_esr_J=heat,
        start_current_A=p / y0,
        end_current_A=p / y1,
    )


def bridge_rows():
    rows = []
    cases = {
        "IDEAL": (1.0, 0.0, 1.0),
        "ETA": (0.90, 0.0, 1.0),
        "ESR": (0.90, 0.02, 1.0),
        "TOL": (0.90, 0.02, 0.8),
        "WARM": (0.90, 0.02, 0.8 * 0.9 * 0.9),
        "ADVERSE": (0.90, 0.02, 0.8 * 0.9 * 0.9 * 0.9),
        "COLD_R": (0.90, 0.04, 0.8 * 0.9 * 0.9 * 0.9),
    }
    for case, params in cases.items():
        for x in (19, 24, 28):
            for y in (14, 16, 18):
                for p in (60, 120, 150, 180, 192, 200, 240, 300):
                    suffix = "" if (x, y, p) == (24, 16, 240) else f"_{x}_{y}_{p}"
                    rows.append(
                        dict(
                            id="H_BRIDGE_" + case + suffix,
                            basis="TR01-08",
                            corner=case,
                            **hold(p, 0.020, x, y, *params),
                        )
                    )
    return rows


def pulse_rows():
    rows = []
    for base in [120, 192, 240]:
        for dt in [0.001, 0.010, 0.020, 0.100, 1.0, 10.0]:
            excess = (300 - 240) * dt
            recovery = excess / (240 - base) if base < 240 else "NO_SPARE"
            rows.append(
                dict(
                    id=f"P{len(rows)+1}",
                    pulse_W=300,
                    duration_s=dt,
                    energy_J=300 * dt,
                    increment_J=excess,
                    baseline_W=base,
                    min_recovery_s=recovery,
                    basis="TR09-10",
                )
            )
    return rows


def shed_rows():
    rows = []
    for dt in [0, 0.001, 0.005, 0.010, 0.020]:
        for reduced in [60, 120]:
            e = 240 * dt + reduced * (0.020 - dt)
            rows.append(
                dict(
                    id=f"R{len(rows)+1}",
                    basis="TR01-04 TR11",
                    total_s=0.020,
                    full_W=240,
                    detect_and_shed_s=dt,
                    reduced_W=reduced,
                    delivered_J=e,
                    terminal_J=e / 0.90,
                    effective_F_zero_ESR=2 * e / 0.9 / (24**2 - 16**2),
                    full_after_detection_J=240 * (0.02 + dt),
                )
            )
    return rows


def charge_rows(bridges):
    rows = []
    for item in bridges:
        if item["id"] not in ["H_BRIDGE_ADVERSE", "H_BRIDGE_TOL", "H_BRIDGE_ESR"]:
            continue
        for limit in [1, 5]:
            # Explore a fresh bank at the opposite tolerance extreme.
            c = item["nominal_F"] * 1.2
            x = item["initial_open_V"]
            t = c * x / limit
            r = item["esr_ohm"]
            rows.append(
                dict(
                    id=f"C{len(rows)+1}",
                    basis="TR01-08 TR12",
                    bank=item["id"],
                    fresh_F=c,
                    open_target_V=x,
                    charger_A=limit,
                    min_charge_s=t,
                    stored_J=c * x * x / 2,
                    terminal_end_V=x + r * limit,
                    ESR_J=limit**2 * r * t,
                    terminal_end_W=(x + r * limit) * limit,
                )
            )
    return rows


def detector_rows(private):
    """Check the earlier design-export observations before modeling the warning."""
    for name, h in {
        "pin-crosscheck.csv": "407f21e9ada80c352a28fa93d8ac32ec67d27543e721befa272ef23ced3a2d81",
        "components.csv": "2ebc4d30cd527c70971845861e87578a622ca2647f721a32e44d3bc307f52153",
    }.items():
        require(digest(private / name) == h, "stale " + name)
    pins = read(private / "pin-crosscheck.csv")
    nets = {(r["ref"], r["pin"]): r["net"] for r in pins if r["comparison"] == "MATCH"}
    for net, pads in {
        "VCC_SRC_FET": "R421.1 Q17.1 C256.1",
        "VIN_SHUTDOWN_TH": "R421.2 R422.1 U69.2 C256.2 C257.1 R1176.1",
        "GND": "U69.3 R422.2 C257.2",
        "VCC_SRC": "Q17.5",
        "VIN_SHUTDOWN_N": "U69.1 R1177.1 R1176.2",
        "VIN_PWR_BAD_N": "R1177.2 J3.L55 Q526.2",
    }.items():
        for pad in pads.split():
            require(nets[tuple(pad.split("."))] == net, "node " + pad)
    hv = [
        r["net"]
        for r in pins
        if r["ref"] == "J3" and r["pin_name"].startswith("SYS_VIN_HV")
    ]
    require(hv == ["VCC_SRC"] * 39, "HV contacts")
    parts = {r["ref"]: r for r in read(private / "components.csv")}
    for ref, bom in {
        "R421": "100kohm 5%",
        "R422": "47kohm 5%",
        "U69": "NCP301LSN20T1G",
        "R1177": "0 OHM",
    }.items():
        require(bom in (parts[ref]["part"] + parts[ref]["AML_row_maker_MPN"]), ref)
    require(
        all(not parts[r]["bom_row"] for r in ("C256", "C257", "R1176")),
        "loading options",
    )
    rows = []
    for a, b in [(0.95, 1.05), (1, 1), (1.05, 0.95)]:
        threshold = 2 * (1 + 100 * a / (47 * b))
        for drop in [0, 0.25]:
            for slope in [100, 1000, 10000]:
                for latency in [0, 0.0001]:
                    lead = (threshold - (7 + drop)) / slope - latency
                    rows.append(
                        dict(
                            id=f"D{len(rows)+1}",
                            basis="TR13-15",
                            r_top_factor=a,
                            r_bottom_factor=b,
                            sense_trip_V=threshold,
                            drop_to_module_V=drop,
                            decay_V_per_s=slope,
                            total_latency_s=latency,
                            lead_s=lead,
                            passive_hold_usable_J_per_F=max(
                                0,
                                ((threshold - slope * latency) ** 2 - (7 + drop) ** 2)
                                / 2,
                            ),
                        )
                    )
    return rows


# Frozen analytical acceptance limits. All waveforms must meet them at every sample.
TOLERANCE = {
    "absolute_V": 5e-5,
    "relative": 1e-5,
    "maximum_end_spread_V": 2e-5,
    "time_error_s": 1e-12,
    "max_step_fractions": [400, 2000, 8000],
}


def fixtures():
    return {
        "path": (
            0.002,
            """Vdc src 0 {v0}
Rfwd src out {rf}
Rret ret 0 {rr}
Iload out ret {il}""",
            "v(out,ret)",
            "",
        ),
        "droop": (
            0.002,
            """Vdc src 0 pwl(0 {v0} .5m {v0} 1.5m {vlow} 2m {vlow})
Rfwd src out {rf}
Rret ret 0 {rr}
Iload out ret {il}""",
            "v(out,ret)",
            "",
        ),
        "cpl": (
            0.002,
            """Vdc src 0 {v0}
Rloop src out {rf+rr}
Bload out 0 i={pout/max(v(out),vguard)}
.nodeset v(out)=23""",
            "v(out)",
            "",
        ),
        "hold": (
            0.020,
            """Cbank bank 0 {cstore} ic={v0}
Resr bank out {res}
Bload out 0 i={pout/eta/max(v(out),vguard)}
.ic v(out)=23.78""",
            "v(out)",
            "uic",
        ),
        "step": (
            0.002,
            """Vdc src 0 {v0}
Rloop src out {rf+rr}
Cbus out 0 {cbus}
Iload out 0 pwl(0 {il/2} .5m {il/2} .51m {il} 2m {il})""",
            "v(out)",
            "",
        ),
        "charge": (
            0.240,
            """Vdc src 0 {v0}
Rchg src out {rch}
Cstore out 0 {cchg} ic=0""",
            "v(out)",
            "uic",
        ),
    }


def analytic(name, t):
    if name == "path":
        return 24 - 10 * 0.1
    if name == "droop":
        return 23 - 5 * max(0, min(1, (t - 0.0005) / 0.001))
    if name == "cpl":
        return (24 + math.sqrt(24**2 - 4 * 0.1 * 240)) / 2
    if name == "hold":
        p = 240 / 0.9
        k = p * 0.02
        y0 = (24 + math.sqrt(24**2 - 4 * k)) / 2
        lo, hi = math.sqrt(k), y0

        def left(y):
            return 0.04 * ((y0 * y0 - y * y) / 2 - k * math.log(y0 / y)) - p * t

        require(left(lo) > 0, "fold")
        for _ in range(60):
            mid = (lo + hi) / 2
            if left(mid) > 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    if name == "step":
        dt = max(0, t - 0.0005)
        tau = 0.001 * 0.1
        ramp = 0.00001
        u = min(ramp, dt)
        # Solve tau dv/dt + v = 24 - R i(t) on a finite-slope ramp.
        response = (u + tau * math.expm1(-u / tau)) / ramp
        response = 1 - (1 - response) * math.exp(-(dt - u) / tau)
        return 23.5 - 0.5 * response
    if name == "charge":
        return 24 * (-math.expm1(-t / (4.8 * 0.010)))
    raise ValueError("unrecognized fixture")


def deck(name, divisions):
    stop, parts, node, initial = fixtures()[name]
    h = stop / divisions
    return f"""D01B {name} / illustrative linear and behavioral devices only
* SI values. TR16-TR18. No manufacturer or project circuit.
.param v0=24 vlow=19 rf=.05 rr=.05 il=10 pout=240 vguard=8 eta=.9
.param res=.02 cstore=.04 cbus=.001 rch=4.8 cchg=.010
.options reltol=1e-8 abstol=1e-11 vntol=1e-9 method=trap
{parts}
.control
set numdgt=16
set wr_singlescale
set wr_vecnames
tran {h} {stop} 0 {h} {initial}
wrdata wave.tsv {node}
quit
.endc
.end
"""


def verify_wave(name, wave, max_step):
    stop = fixtures()[name][0]
    times = [q[0] for q in wave]
    eps = TOLERANCE["time_error_s"]
    require(
        len(wave) >= 2
        and 0 <= times[0] <= max_step + eps
        and abs(times[-1] - stop) <= eps,
        "missing interval",
    )
    require(
        all(0 < b - a <= max_step + eps for a, b in zip(times, times[1:])), "time grid"
    )
    errors = []
    for t, y in wave:
        require(math.isfinite(t) and math.isfinite(y), "invalid sample")
        if name in {"hold", "cpl"}:
            require(y > 8, "guard active")
        ref = analytic(name, t)
        errors.append(abs(y - ref))
        require(
            errors[-1] <= TOLERANCE["absolute_V"] + TOLERANCE["relative"] * abs(ref),
            f"{name} waveform {t} {y} {ref}",
        )
    return dict(
        samples=len(wave),
        end_V=wave[-1][1],
        expected_V=analytic(name, stop),
        max_absolute_error_V=max(errors),
        min_V=min(y for t, y in wave),
    )


def simulate(output):
    rows = []
    version = subprocess.check_output(["ngspice", "-v"], text=True)
    (output / "ngspice-version.txt").write_text(version)
    for name, (stop, *_) in fixtures().items():
        ends = []
        for d in TOLERANCE["max_step_fractions"]:
            tag = f"{name}_{d}"
            root = output / tag
            root.mkdir()
            (root / "fixture.cir").write_text(deck(name, d))
            result = subprocess.run(
                ["ngspice", "-n", "-b", "fixture.cir"],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=30,
            )
            log = result.stdout + "\n" + result.stderr
            (root / "run.log").write_text(log)
            require(
                result.returncode == 0
                and all(
                    t not in log.lower()
                    for t in ["warning", "abort", "error", "failed", "singular"]
                ),
                "ngspice " + tag,
            )
            lines = (root / "wave.tsv").read_text().splitlines()
            require(
                lines[0].split() == ["time", fixtures()[name][2]], "waveform header"
            )
            wave = [tuple(map(float, l.split())) for l in lines[1:]]
            record = verify_wave(name, wave, stop / d)
            ends.append(record["end_V"])
            rows.append(
                dict(
                    id=tag, basis="TR16-18", fixture=name, max_step_s=stop / d, **record
                )
            )
        require(
            max(ends) - min(ends) <= TOLERANCE["maximum_end_spread_V"],
            "time step spread",
        )
        for row in rows[-len(ends) :]:
            row["end_spread_V"] = max(ends) - min(ends)
    return rows


def early_rows(bridges):
    case = next(r for r in bridges if r["id"] == "H_BRIDGE_ADVERSE")
    rows = []
    for y in (18.0, 20.0, 22.0):
        p = case["delivered_W"] / case["eta"]
        k = p * case["esr_ohm"]
        floor = case["terminal_floor_V"]
        lead = (
            case["effective_F"]
            * ((y * y - floor * floor) / 2 - k * math.log(y / floor))
            / p
        )
        for dt in (0.0, 0.0001):
            rows.append(
                dict(
                    id="W" + str(len(rows) + 1),
                    basis="TR01-08 TR15 TR19",
                    bank=case["id"],
                    terminal_trip_V=y,
                    delay_s=dt,
                    lead_after_delay_s=lead - dt,
                    remaining_deliverable_J=case["delivered_W"] * max(0, lead - dt),
                )
            )
    return rows


def metadata(name, records):
    plane = {
        "hold": "Open initial to loaded terminal floor. W after conversion",
        "warning": "Loaded bank terminals. J after conversion",
        "pulses": "Adapter output",
        "detector": "Pre-gate rail versus local commercial module HV",
        "shedding": "Load and zero ESR bank",
        "charge": "Charger output and storage element",
        "simulation": "Fixture receiving terminals",
    }[name]
    for r in records:
        r.update(
            plane=plane,
            ambient_C="27" if name == "simulation" else "0 to 50 screen only",
            source="ORION-X64 D01-B",
            revision="REV-A",
            locator="CP6 TRANSIENT_INPUTS.csv by basis",
            applicability="SENSITIVITY_CASE",
            classification="DERIVED_CALCULATION",
            confidence="CONDITIONAL",
            verification=(
                "SIMULATION_COMPARED" if name == "simulation" else "ANALYTICAL_ONLY"
            ),
        )
    return records


def package(folder, archive):
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    (folder / "SHA256SUMS").write_text(
        "".join(f"{digest(f)}  {f.relative_to(folder)}\n" for f in files)
    )
    files.append(folder / "SHA256SUMS")
    with ZipFile(archive, "x", compression=ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(folder))
    with tempfile.TemporaryDirectory() as tmp, ZipFile(archive) as z:
        require(z.testzip() is None and len(z.namelist()) == len(files), "ZIP CRC")
        z.extractall(tmp)
        for f in files:
            require(
                digest(f) == digest(Path(tmp) / f.relative_to(folder)), "ZIP readback"
            )
        subprocess.run(
            ["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=tmp, check=True
        )
    print(len(files), "files checked", digest(archive))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out", required=True, type=Path, help="new private output directory"
    )
    ap.add_argument("--private", type=Path, default=Path("/workspace/d01a/evidence"))
    ap.add_argument(
        "--initial-trial", type=Path, help="retain the original rejected hold grid"
    )
    ap.add_argument("--archive", type=Path)
    ap.add_argument(
        "--without-reference",
        action="store_true",
        help="Skip protected input join and detector.csv only",
    )
    args = ap.parse_args()
    o = args.out
    o.mkdir(parents=True)
    (o / "tolerances.json").write_text(json.dumps(TOLERANCE, indent=2) + "\n")
    here = Path(__file__).resolve()
    inputs = (
        here.parents[3] / "engineering/power/budget"
        if here.parent.name == "budget"
        else here.parent
    )
    for f in [inputs / "TRANSIENT_INPUTS.csv", inputs / "TRANSIENTS.md", here]:
        shutil.copyfile(f, o / f.name)
    bridges = bridge_rows()
    sets = {
        "hold": bridges,
        "pulses": pulse_rows(),
        "shedding": shed_rows(),
        "charge": charge_rows(bridges),
        "warning": early_rows(bridges),
        "simulation": simulate(o),
    }
    if not args.without_reference:
        sets["detector"] = detector_rows(args.private)
    for name, rows in sets.items():
        export(o / (name + ".csv"), metadata(name, rows))
        print(name, len(rows))
    if args.initial_trial is not None:
        failed = o / "initial_rejected"
        failed.mkdir()
        ends = []
        for d in [100, 500, 2000]:
            run = failed / f"hold_{d}"
            run.mkdir()
            for name in ["wave.tsv", "run.log", "fixture.cir"]:
                shutil.copyfile(args.initial_trial / run.name / name, run / name)
            values = (run / "wave.tsv").read_text().splitlines()[-1].split()
            ends.append(float(values[-1]))
        spread = max(ends) - min(ends)
        require(spread > TOLERANCE["maximum_end_spread_V"], "initial records changed")
        (failed / "status.json").write_text(
            json.dumps(dict(status="REJECTED", end_V=ends, spread_V=spread)) + "\n"
        )
    if args.archive:
        package(o, args.archive)


if __name__ == "__main__":
    main()
