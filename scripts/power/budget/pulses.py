"""D01-B-R1 CP6. Derive repeated-event screens and draw the preserved waveforms."""

from __future__ import annotations
import csv
import hashlib
import math
from pathlib import Path
import shutil
import argparse
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

SOURCE = "9a11191dcf3af959d9edf9cedb87733bd913064d46bba790bf52eb9a4a2ddcde"
BUDGET = "8c5abf652dce6c9e9e1d7505fa4944c68bf484f79dddfe0838dc9b6b509a0ebc"
SIM = "ORION-X64-D01B-Simulation.zip"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def save(p, rows):
    with p.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def basis(i, plane):
    return dict(
        id=i,
        plane=plane,
        source="ORION-X64 D01-B-R1",
        revision="REV-A",
        section="PULSES.md " + i.split("-")[0],
        classification="DERIVED_CALCULATION",
        applicability="SENSITIVITY_CASE",
        confidence="CONDITIONAL",
        verification="SOFTWARE_ONLY",
    )


def periodic(t, b, m, eta):
    """One rectangular pulse each m*t seconds. Recharge only between pulses."""
    check(
        0 < t < math.inf and 0 <= b <= 240 and 1 < m < math.inf and 0 < eta <= 1,
        "pulse inputs",
    )
    excess = 60 * t
    off = (m - 1) * t
    mean = (300 * t + b * off) / (m * t)
    mean_charged = mean + excess * (1 / eta - 1) / (m * t)
    margin = (240 - b) * off * eta - excess
    return dict(
        temperature_C="0 to 50",
        pulse_W=300,
        baseline_W=b,
        duration_s=t,
        period_s=m * t,
        repetition_Hz=1 / (m * t),
        recovery_eta=eta,
        delivered_mean_W=mean,
        min_replenished_mean_W=mean_charged,
        recharge_margin_J=margin,
        reserve_margin_W=240 - 1.25 * mean_charged,
        sustainable_energy="NO" if margin < 0 else "ENERGY_ONLY",
    )


def high(x, k):
    check(math.isfinite(x) and x > 0 and x * x > 4 * k >= 0, "high branch")
    return 0.5 * (x + math.sqrt(x * x - 4 * k))


def available(p, c=0.04, r=0.02, x=24, y=16):
    """p at protected bus, c effective, x internal initial voltage, y terminal floor."""
    check(
        0 < p < math.inf
        and 0 < c < math.inf
        and 0 <= r < math.inf
        and 0 < y < math.inf,
        "SI inputs",
    )
    k = r * p
    y0 = high(x, k)
    check(y0 >= y > math.sqrt(k), "terminal floor")
    return c * ((y0 - y) * (y0 + y) / 2 - k * math.log1p((y0 - y) / y)) / p


def event(p, x, dt=0.020, c=0.04, r=0.02, y=16):
    """Return voltage and energy at interruption end or at the first floor crossing."""
    check(dt > 0 and math.isfinite(dt), "duration")
    start = high(x, p * r)
    limit = available(p, c, r, x, y)
    if limit >= dt:
        lo, hi = y, start
        for _ in range(62):
            v = (lo + hi) / 2
            if available(p, c, r, x, v) > dt:
                lo = v
            else:
                hi = v
        stop = (lo + hi) / 2
    else:
        stop = y
    end = stop + p * r / stop
    e_load = p * min(dt, limit)
    e_cap = c * (x * x - end * end) / 2
    check(e_cap - e_load >= -1e-10, "energy")
    return dict(
        start_open_V=x,
        start_terminal_V=start,
        available_s=limit,
        duration_s=dt,
        served_s=min(dt, limit),
        end_open_V=end,
        end_terminal_V=stop,
        load_J=e_load,
        ESR_J=e_cap - e_load,
        full_interval="YES" if limit >= dt else "UVLO",
    )


def repeat(p, charge, gap, n=10):
    check(
        0 < charge < math.inf and 0 <= gap < math.inf and type(n) == int and n > 0,
        "recovery",
    )
    rows = []
    x = 24.0
    for j in range(n):
        a = event(p, x)
        end = a["end_open_V"]
        required = 0.04 * (24 - end) / charge
        recovery = min(required, gap) if a["full_interval"] == "YES" else 0.0
        x = min(24.0, end + charge * recovery / 0.04)
        rows.append(
            dict(
                event=j + 1,
                bus_W=p,
                charge_A=charge,
                gap_s=gap,
                **a,
                needed_full_recovery_s=required,
                actual_charge_s=recovery,
                restored_open_V=x,
                recharge_J=0.04 * (x * x - end * end) / 2 + 0.02 * charge**2 * recovery,
            )
        )
        if a["full_interval"] == "UVLO":
            break
    return rows


def additions(out, loads, pulses):
    rows = []
    for pulse in pulses:
        for multiplier in [2, 5, 10, 100]:
            for eta in [0.9, 1.0]:
                rows.append(
                    dict(
                        **basis(f"RP-{len(rows)+1}", "adapter equivalent"),
                        **periodic(
                            float(pulse["duration_s"]),
                            float(pulse["baseline_W"]),
                            multiplier,
                            eta,
                        ),
                    )
                )
    save(out / "periodic.csv", rows)
    response = []
    for row in loads:
        p = float(row["bus_W"])
        check(
            row["plane"] == "protected bus"
            and row["feed"] == "STORAGE"
            and math.isclose(p * 0.02, float(row["energy_J"]), rel_tol=1e-12),
            "CP4 plane",
        )
        for current in [1.0, 5.0]:
            for recovery in [0.020, 0.100, 0.500]:
                for sample in repeat(p, current, recovery):
                    response.append(
                        dict(
                            **basis(f"RI-{len(response)+1}", "protected bus"),
                            scenario=row["scenario"],
                            point=row["point"],
                            temperature_C=25,
                            **sample,
                        )
                    )
    save(out / "interruption.csv", response)


def fit(p, steps):
    """Read retained native time base. No inserted or extrapolated simulator points."""
    lines = (p / (steps + "_8000") / "wave.tsv").read_text().splitlines()[1:]
    a = [tuple(map(float, row.split())) for row in lines]
    end = {"hold": 0.020, "droop": 0.002, "charge": 0.240}[steps]
    check(
        0 <= a[0][0] <= end / 8000
        and abs(a[-1][0] - end) < 1e-12
        and all(0 < b[0] - r[0] <= end / 8000 + 1e-12 for r, b in zip(a, a[1:]))
        and all(math.isfinite(y) for t, y in a),
        "simulation time base",
    )
    return a


def wave_data(p):
    droop = fit(p, "droop")
    hold = fit(p, "hold")
    charge = fit(p, "charge")
    # Voltage traces reconstruct the current and internal energy via fixture laws.
    q = 240 / 0.9
    return [
        ("Source", [(t * 1e3, y + 10 * 0.1) for t, y in droop]),
        ("Receiving", [(t * 1e3, y) for t, y in droop]),
        ("CPL", [(t * 1e3, q / y) for t, y in hold]),
        ("Stored", [(t * 1e3, 0.04 * (y + 0.02 * q / y) ** 2 / 2) for t, y in hold]),
        ("Charging", [(t * 1e3, (24 - y) / 4.8) for t, y in charge]),
        ("ESR", [(t * 1e3, 0.02 * (q / y) ** 2) for t, y in hold]),
    ]


def sweep_data():
    # Query the inverse model, preserving the open-to-loaded distinction.
    return [
        [
            (f"{p} W", [(m, 1e3 * available(p / 0.9, c=m / 1e3)) for m in range(2, 61)])
            for p in (120, 240, 300)
        ],
        [
            (f"{x} V", [(p, 1e3 * available(p / 0.9, x=x)) for p in range(120, 301, 2)])
            for x in (19, 24, 28)
        ],
        [
            (
                f"{y} V",
                [(r, 1e3 * available(240 / 0.9, r=r / 1e3, y=y)) for r in range(0, 81)],
            )
            for y in (14, 16, 18)
        ],
    ]


def render(root, target):
    """Two vector plates. All measurements, axes and text stay in the page bounds."""
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    for key, style in [("OS", "Regular"), ("OSB", "Bold")]:
        pdfmetrics.registerFont(
            TTFont(key, f"/usr/share/fonts/truetype/open-sans/OpenSans-{style}.ttf")
        )
    c = Canvas(str(target / "Transient-Plates.pdf"), pagesize=(1200, 840), invariant=1)
    c.setTitle("ORION-X64 · D01-B · interruption studies")
    ink = "#102F43"
    teal = "#007969"
    blue = "#185D92"
    amber = "#A65711"
    grey = "#456172"
    rule = "#C8D8DC"
    white = "#FFFFFF"

    def text(x, y, t, size=12, color=ink, b=False, align="left", width=1120):
        f = "OSB" if b else "OS"
        w = pdfmetrics.stringWidth(t, f, size)
        if align == "right":
            x -= w
        elif align == "center":
            x -= w / 2
        check(
            0 <= x and x + w <= 1200 and 0 < y < 840 and w <= width,
            ("clip", x, y, t, w, width),
        )
        c.setFont(f, size)
        c.setFillColor(HexColor(color))
        c.drawString(x, 840 - y, t)

    def line(x, y, s, t, col=rule, weight=0.65, dash=None):
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(weight)
        c.setDash(dash or [])
        c.line(x, 840 - y, s, 840 - t)

    def box(x, y, w, h, col):
        c.setFillColor(HexColor(col))
        c.rect(x, 840 - y - h, w, h, stroke=0, fill=1)

    def header(n, title, note):
        c.bookmarkPage(n)
        c.addOutlineEntry(title, n)
        box(0, 0, 1200, 6, teal)
        text(
            40,
            33,
            "ORION-X64      /      REV-A     +     POWER BUDGET     /     GENERIC FIXTURES",
            12,
            teal,
            True,
        )
        text(1160, 33, "D01-B      /      APPENDIX  " + n, 13, ink, True, "right")
        text(40, 74, title, 28, ink, True)
        text(41, 100, note, 13, grey)
        line(40, 114, 1160, 114)

    def footer(title, body, ref):
        box(40, 717, 1120, 62, ink)
        text(56, 741, title, 13, "#95EBDA", True)
        text(56, 763, body, 12.5, white, width=1088)
        text(40, 813, ref, 11, grey, width=840)
        text(
            1160,
            813,
            "PRIVATE      /      GATE 8 FAIL      /      GATE 9 HOLD",
            11,
            amber,
            True,
            "right",
        )
        c.showPage()

    def plot(index, label, sub, series, xt, yt, xname, yname, note, goal=False):
        x = 40 + ((index - 1) % 2) * 574
        y = 128 + ((index - 1) % 4 // 2) * 294
        text(x, y + 17, f"{index:02}", 14, teal, True)
        text(x + 29, y + 17, label, 17, ink, True, width=506)
        text(x, y + 39, sub, 12, grey, width=541)
        left = x + 39
        right = x + 525
        top = y + 82
        bottom = y + 217

        def px(q):
            return left + (q - xt[0]) / (xt[-1] - xt[0]) * (right - left)

        def py(q):
            return bottom - (q - yt[0]) / (yt[-1] - yt[0]) * (bottom - top)

        text(x, y + 65, yname, 11.7, grey, True, width=186)
        box(left, top, right - left, bottom - top, "#F3F7F8")
        for a in xt:
            text(px(a), bottom + 16, f"{a:g}", 11, grey, False, "center")
            line(px(a), top, px(a), bottom, "#DDE7EB")
        for a in yt:
            text(left - 9, py(a) + 4, f"{a:g}", 11, grey, False, "right")
            line(left, py(a), right, py(a))
        line(left, top, left, bottom, grey)
        line(left, bottom, right, bottom, grey)
        text((left + right) / 2, bottom + 35, xname, 11.7, grey, True, "center")
        if goal:
            line(left, py(20), right, py(20), ink, 1.35, [4, 4])
        colors = [teal, blue, amber]
        c.setLineJoin(1)
        for j, (name, values) in enumerate(series):
            color = colors[j]
            dash = [7, 3] if j == 1 else [3, 2] if j == 2 else []
            if len(series) > 1:
                u = right - 102 * (len(series) - j)
                line(u, y + 61, u + 21, y + 61, color, 2.3, dash)
                text(u + 26, y + 65, name, 11.5, color, True, width=76)
            path = c.beginPath()
            # Keep the 8,000-step samples for export. Subsample only the drawn curve.
            stride = max(1, len(values) // 600)
            for k, (a, v) in enumerate(values):
                check(
                    xt[0] <= a <= xt[-1] + 1e-10 and yt[0] <= v <= yt[-1],
                    ("range", a, v),
                )
                if k == 0:
                    path.moveTo(px(a), 840 - py(v))
                elif k % stride == 0 or k == len(values) - 1:
                    path.lineTo(px(a), 840 - py(v))
            c.setStrokeColor(HexColor(color))
            c.setLineWidth(2.55)
            c.setDash(dash)
            c.drawPath(path, stroke=1, fill=0)
            c.setDash([])
        text(x, y + 276, note, 12, ink, width=542)

    wave = wave_data(root)
    times = [0, 5, 10, 15, 20]
    header(
        "T1",
        "What happens during a supply disturbance",
        "Three separate ngspice fixtures at 27 °C. Curves use saved voltage samples and the stated circuit equations. Each fixture has its own time axis.",
    )
    plot(
        1,
        "Input voltage during a brownout",
        "10 A constant current through two 50 mΩ loop legs.",
        wave[:2],
        [0, 0.5, 1, 1.5, 2],
        [17, 19, 21, 23, 25],
        "Time (ms)",
        "Voltage (V)",
        "The source ramps from 24 to 19 V. The receiving node ends at 18 V.",
    )
    plot(
        2,
        "Load current after source removal",
        "Constant 240 W output at 90% efficiency. Current at the bank terminals.",
        wave[2:3],
        times,
        [10, 12, 14, 16],
        "Time (ms)",
        "Load current (A)",
        "Current rises from 11.22 to 15.52 A as the terminal voltage falls.",
    )
    plot(
        3,
        "Stored energy during discharge",
        "40 mF effective, 20 mΩ ESR. Internal voltage equals terminal voltage plus IR.",
        wave[3:4],
        times,
        [5, 7, 9, 11, 13],
        "Time (ms)",
        "Stored energy (J)",
        "Energy left at 20 ms includes the unusable energy below the cutoff.",
    )
    plot(
        4,
        "Capacitor current during precharge",
        "Separate empty 10 mF capacitor charged from 24 V through 4.8 Ω.",
        wave[4:5],
        [0, 48, 96, 144, 192, 240],
        [0, 1, 2, 3, 4, 5, 6],
        "Time (ms)",
        "Charge current (A)",
        "The current falls from 5 A to 34 mA in five time constants.",
    )
    footer(
        "Numerical guard    /    Initial hold-up grid rejected",
        "The first endpoint spread was 23.318 µV. Refining the three grids reduced it to 1.187 µV against the unchanged 20 µV limit. No physical test is implied.",
        "TR16–18    /    ngspice 47    /    Selected 8,000-division runs    /    See simulation.csv and initial_rejected in the private ZIP.",
    )
    header(
        "T2",
        "How long can the load stay powered?",
        "The dashed navy line marks the 20 ms goal. Analytical sweeps vary one axis and the legend parameter. Initial voltage is internal. Cutoff is at the loaded terminals.",
    )
    cap, load, esr = sweep_data()
    plot(
        5,
        "Instantaneous bank dissipation",
        "Same isolated bank as T1 plots 02–03. ESR heating is I²R.",
        wave[5:],
        times,
        [2, 3, 4, 5],
        "Time (ms)",
        "ESR loss (W)",
        "This loss excludes conversion heat. It rises as the bus discharges.",
    )
    plot(
        6,
        "Time versus effective capacitance",
        "24 V initial, 16 V cutoff, 20 mΩ ESR. Curves show output power.",
        cap,
        [0, 10, 20, 30, 40, 50, 60],
        [0, 20, 40, 60, 80],
        "Effective capacitance (mF)",
        "Hold time (ms)",
        "At 240 W, the model needs 34.97 mF effective before tolerance allowances.",
        True,
    )
    plot(
        7,
        "Time versus delivered load",
        "40 mF effective, 16 V cutoff, 20 mΩ ESR. Curves show initial voltage.",
        load,
        [120, 150, 180, 210, 240, 270, 300],
        [0, 20, 40, 60, 80],
        "Output power (W)",
        "Hold time (ms)",
        "With 19 V initial charge this example misses the goal across the plotted range.",
        True,
    )
    plot(
        8,
        "Sensitivity to series resistance",
        "40 mF effective, 24 V initial, 240 W delivered. Curves show terminal cutoff.",
        esr,
        [0, 20, 40, 60, 80],
        [12, 16, 20, 24, 28, 32],
        "Series resistance (mΩ)",
        "Hold time (ms)",
        "A higher conversion floor reduces usable energy even at zero ESR.",
        True,
    )
    footer(
        "Repeated outage    /    S19 high sensitivity at 235.85 W on the protected bus",
        "24 V, 40 mF, 20 mΩ, 16 V floor. The first 20 ms outage passes. After 20 ms at 5 A recharge, the next reaches cutoff in 14.23 ms. Recharge power is unverified.",
        "TR01–08 and RI    /    Sweeps at 90% net conversion efficiency    /    Sensitivity only. No chosen capacitor or UVLO setting.",
    )
    c.save()


def replay(root, target, loads):
    target.mkdir(parents=True)
    additions(target, loads, read(root / "pulses.csv"))
    save(target / "bridge-inputs.csv", loads)
    render(root, target)
    sweeps = []
    for plate, group in enumerate(sweep_data(), 6):
        for title, pts in group:
            for x, y in pts:
                sweeps.append(
                    dict(
                        **basis(f"RS-{len(sweeps)+1}", "bank to converted load"),
                        temperature_C="0 to 50 screen",
                        plot=plate,
                        legend=title,
                        x_unit={6: "F", 7: "W", 8: "ohm"}[plate],
                        x=x if plate == 7 else x / 1000,
                        time_s=y / 1000,
                    )
                )
    save(target / "sweeps.csv", sweeps)


def manifest(root, ledger):
    paths = []
    for line in (root / ledger).read_text().splitlines():
        expected, name = line.split("  ", 1)
        p = root / name
        check(
            p.resolve().is_relative_to(root.resolve()) and digest(p) == expected, name
        )
        paths.append(name)
    check(len(paths) == len(set(paths)), "duplicate manifest key")
    return set(paths)


def build(src, budget, target, archive):
    check(digest(src) == SOURCE and digest(budget) == BUDGET, "source identity")
    here = Path(__file__).resolve()
    guide = here.parents[3] / "engineering/power/budget/PULSES.md"
    target.mkdir(parents=True)
    with ZipFile(src) as original:
        check(original.testzip() is None, "original CRC")
        original.extractall(target)
        check(
            manifest(target, "SHA256SUMS") | {"SHA256SUMS"} == set(original.namelist()),
            "base zip inventory",
        )
    (target / "SHA256SUMS").rename(target / "ORIGINAL.SHA256SUMS")
    r = target / "R1"
    loads = [
        a
        for a in read(budget)
        if a["scenario"] in {"S19", "S20"} and a["temperature_C"] == "25"
    ]
    check(len(loads) == 6, "S19 and S20")
    replay(target, r, loads)
    for f in [here, guide]:
        shutil.copyfile(f, r / f.name)
    files = sorted(p for p in target.rglob("*") if p.is_file())
    (target / "SHA256SUMS").write_text(
        "".join(f"{digest(p)}  {p.relative_to(target)}\n" for p in files)
    )
    with ZipFile(archive, "x", compression=ZIP_DEFLATED) as z:
        for f in files + [target / "SHA256SUMS"]:
            z.write(f, f.relative_to(target))
    with tempfile.TemporaryDirectory(dir=target.parent) as folder, ZipFile(
        archive
    ) as z:
        check(z.testzip() is None, "CRC")
        out = Path(folder)
        z.extractall(out)
        check(
            manifest(out, "SHA256SUMS") | {"SHA256SUMS"} == set(z.namelist()), "payload"
        )
        check(len(manifest(out, "ORIGINAL.SHA256SUMS")) == 76, "base manifest")
        replay(out, out / "rerun", read(out / "R1" / "bridge-inputs.csv"))
        for f in (out / "rerun").iterdir():
            check(digest(f) == digest(out / "R1" / f.name), "replay " + f.name)
        print(
            len(z.namelist()),
            "members verified including fresh replay",
            digest(archive),
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, type=Path, help="unused output path")
    ap.add_argument("--root", type=Path, default=Path("/workspace/d01b"))
    ap.add_argument(
        "--replay",
        type=Path,
        help="verify extracted archive and regenerate R1 derivatives",
    )
    a = ap.parse_args()
    if a.replay:
        manifest(a.replay, "SHA256SUMS")
        replay(a.replay, a.out, read(a.replay / "R1" / "bridge-inputs.csv"))
    else:
        build(
            a.root / "evidence" / SIM,
            a.root / "cp4/budget.csv",
            a.out,
            a.out.parent / SIM,
        )
