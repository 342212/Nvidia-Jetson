"""D01-C1 analytical cross-check of the independent Newton forecast.

Use SI units and a complete lumped loop. These are static equilibria only.
No supply rating, conductor continuity or transient stability is inferred.
"""

import math
import re
from dataclasses import dataclass
from decimal import Context, Decimal as D, localcontext
from fractions import Fraction

TOL = D("1e-48")


def number(x):
    """Accept exact decimal inputs only. Bound arithmetic costs and exponents."""
    if type(x) is str:
        if len(x) > 1024 or not re.fullmatch(
            r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,4})?", x
        ):
            raise ValueError("SI decimal required")
    elif type(x) not in (D, int):
        raise ValueError("SI decimal required")
    x = D(x)
    if not x.is_finite() or len(x.as_tuple().digits) > 512 or abs(x.adjusted()) > 1000:
        raise ValueError("invalid or unsupported SI magnitude")
    return x


@dataclass(frozen=True)
class Feed:
    current_A: D
    terminal_V: D
    low_branch_V: D | None
    low_branch_A: D | None
    disc_V2: D
    condition: D
    loss_W: D


def solve(v, r, p, *, limit_A=None):
    """Return the lower-current branch and the alternative for comparison.

    Low branch means *low receiving voltage*. For P=0 and R>0 this
    alternative represents the mathematical short circuit, never the load.
    At zero demand condition is its continuous limit from above.
    """
    v, r, p = map(number, (v, r, p))
    limit = None if limit_A is None else number(limit_A)
    if v <= 0 or r < 0 or p < 0 or (limit is not None and limit < 0):
        raise ValueError("feed domain")
    # Enough digits for both products before near-fold subtraction.
    digits = max(len(x.as_tuple().digits) for x in (v, r, p))
    with localcontext(Context(prec=max(96, 2 * digits + 16))):
        disc = v * v - 4 * r * p
        if disc < 0:
            raise ValueError("infeasible")
        if disc == 0:
            raise ValueError("fold")
        s = disc.sqrt()
        hi = (v + s) / 2
        i = p / hi
        loss = r * i * i
        lo = r * i if r else None
        other = hi / r if r else None
        if limit is not None:
            # Compare exactly on the increasing side of P(I). A rounded
            # current can spuriously equal a tightly specified ceiling.

            top, volts, ohms = map(Fraction, (limit, v, r))
            if 2 * ohms * top < volts and top * (volts - ohms * top) < Fraction(p):
                raise ValueError("source current")
        if r and not (0 <= lo < hi and i < other):
            raise ValueError("branch separation")
        for a, b in [(v * i, p + loss), (v, hi + r * i), (hi * i, p)] + (
            [(other * lo, p), (v * other, p + r * other * other)] if r else []
        ):
            if abs(a - b) > D("1e-75") * max(abs(a), abs(b)):
                raise ValueError("power or voltage residual")
        return Feed(i, hi, lo, other, disc, hi / s, loss)


# Rebuild each cut from source current and the cumulative path drop.
PATH = (
    ("wire", "cable_output"),
    ("inlet", "protection_input"),
    ("protection", "protection_output"),
    ("board", "protected_bus"),
)
FIELDS = [
    "current_A",
    "terminal_V",
    "low_branch_V",
    "low_branch_A",
    "fold_W",
    "adapter_W",
    "feed_W",
]
for segment, node in PATH:
    FIELDS.extend((segment + "_W", node + "_V", node + "_W"))


def audit(rows):
    """Compare the complete v2 forecast, supplied by the caller after hashing."""
    keys = {
        (f"S{n:02d}", level, v, t)
        for n in range(1, 32)
        for level in ("low", "mid", "high")
        for t in ("0", "25", "40", "50")
        for v in (("NA",) if n in (19, 20) else ("19", "24", "28"))
    }
    worst = dict.fromkeys(FIELDS, D(0))
    max_condition = D(0)
    limits = []
    adapter = storage = 0
    with localcontext(Context(prec=96)):
        for row in rows:
            key = tuple(
                str(row[k]) for k in ("scenario", "point", "voltage_V", "temperature_C")
            )
            if key not in keys:
                raise ValueError(("unexpected or repeated case", key))
            keys.remove(key)
            p = number(row["bus_W"])
            if key[2] == "NA":
                if (
                    (row["feed"], row["plane"]) != ("STORAGE", "protected bus")
                    or p < 0
                    or number(row["protected_bus_W"]) != p
                    or any(row[k] != "NA" for k in FIELDS if k != "protected_bus_W")
                ):
                    raise ValueError(("storage path", key))
                storage += 1
                continue
            if (row["feed"], row["plane"]) != ("ADAPTER", "adapter"):
                raise ValueError(("adapter path", key))
            adapter += 1
            v, t = map(number, key[2:])
            wire = D(".04") * (1 + D(".00393") * (t - 25))
            legs = (wire, D(".010"), D(".012"), D(".008"))
            r = sum(legs)
            f = solve(v, r, p)
            if f.condition > max_condition:
                max_condition = f.condition
                limits = []
            if f.condition == max_condition:
                limits.append(key)
            i = f.current_A
            expected = dict(
                current_A=i,
                terminal_V=f.terminal_V,
                low_branch_V=f.low_branch_V,
                low_branch_A=f.low_branch_A,
                fold_W=v * v / (4 * r),
                adapter_W=v * i,
                feed_W=f.loss_W,
            )
            cumulative = D(0)
            for (segment, node), z in zip(PATH, legs, strict=True):
                cumulative += z
                expected[segment + "_W"] = i * i * z
                expected[node + "_V"] = v - i * cumulative
                expected[node + "_W"] = v * i - i * i * cumulative
            for k in FIELDS:
                delta = abs(number(row[k]) - expected[k])
                if delta > TOL * max(1, abs(expected[k])):
                    raise ValueError(("Newton comparison", key, k, delta))
                worst[k] = max(worst[k], delta)
        if keys:
            raise ValueError(("missing cases", len(keys)))
    return dict(
        adapter_rows=adapter,
        storage_rows=storage,
        fields_per_row=len(FIELDS),
        max_abs_by_field={k: str(x) for k, x in worst.items()},
        tolerance="1e-48 * max(1, abs(analytical SI))",
        peak_condition=str(max_condition),
        peak_keys=[list(x) for x in sorted(limits)],
    )


def probes():
    """Synthetic arithmetic fixtures. The binary64 paths illustrate failure."""
    result = {}
    for name, v, r, p in (
        ("ideal_wire", 24, 0, 240),
        ("zero_demand", 24, ".07", 0),
        ("nominal", 24, ".07", "187.52"),
        ("high_R", 10, 2, 8),
        ("tiny_R", 24, "1e-30", 240),
        ("below_fold", 2, 1, ".999999999999"),
        ("near_fold", 2, 1, ".99999999999999999999"),
    ):
        f = solve(v, r, p)
        entry = {k: None if x is None else str(x) for k, x in vars(f).items()}
        entry.update(source_V=v, loop_ohm=r, bus_W=p)
        if r:
            rf = float(r)
            disc = v * v - 4 * rf * float(p)
            entry.update(
                binary64_D=disc, binary64_subtractive_A=(v - math.sqrt(disc)) / (2 * rf)
            )
        result[name] = entry
    return result
