"""Conservative, nonnegative interval flow in SI. Evaluate one operating state at a time."""

from fractions import Fraction as F
from graphlib import TopologicalSorter
from dataclasses import dataclass
import re


def need(ok, message):
    if not ok:
        raise ValueError(message)


@dataclass(frozen=True)
class Band:
    lo: F
    hi: F

    def __post_init__(self):
        need(0 <= self.lo <= self.hi, "range")

    def __add__(self, b):
        return Band(self.lo + b.lo, self.hi + b.hi)

    def __mul__(self, b):
        return Band(self.lo * b.lo, self.hi * b.hi)

    def __truediv__(self, b):
        need(b.lo > 0, "division by zero")
        return Band(self.lo / b.hi, self.hi / b.lo)

    def values(self):
        return [float(self.lo), float(self.hi)]


Z = Band(F(0), F(0))
UNITS = {
    p + unit: (unit, F(factor))
    for unit in ["W", "A", "V", "ohm", "F", "J", "s", "ratio"]
    for p, factor in [("", 1), ("m", "0.001"), ("u", "0.000001")]
}
UNITS["%"] = ("ratio", F("0.01"))


def value(q, dimension, mode="SENSITIVITY", verified=None):
    if q is None:
        return None
    need(
        isinstance(q, (tuple, list)) and len(q) == 3,
        "quantity requires bounds, unit, basis",
    )
    bounds, unit, basis = q
    need(unit in UNITS and UNITS[unit][0] == dimension, "units")
    if basis != "SENSITIVITY":
        need(
            basis in (verified or {})
            and verified[basis] == (bounds, unit, "OPERATING"),
            "unsupported or stress input",
        )
    else:
        need(mode == "SENSITIVITY", "scenario in evidence run")
    need(
        not re.search(
            r"EL0(?:0[1-9]|1[014])|REQ-PWR-00(?:0[1-9]|1[014])|ABSOLUTE", basis, re.I
        ),
        "stress input",
    )
    a, b = bounds if isinstance(bounds, (tuple, list)) else (bounds, bounds)
    factor = UNITS[unit][1]
    return Band(F(str(a)) * factor, F(str(b)) * factor)


def sensitivity(x, unit):
    return (x, unit, "SENSITIVITY")


def combine(op, *args):
    return None if None in args else op(*args)


def add(*terms):
    return combine(lambda *x: sum(x, Z), *terms)


def mul(a, b):
    return combine(lambda x, y: x * y, a, b)


def div(a, b):
    return combine(lambda x, y: x / y, a, b)


def check_limit(current, limit):
    if current is None or limit is None:
        return "UNKNOWN"
    if current.hi <= limit.lo:
        return "WITHIN_SCENARIO"
    if current.lo > limit.hi:
        return "EXCEEDED"
    return "OVERLAP"


def conversion(p, eta):
    if eta is None:
        return None, None
    need(eta.lo > 0 and eta.hi <= 1, "efficiency")
    return div(p, eta), mul(p, Band(1 / eta.hi - 1, 1 / eta.lo - 1))


def wiring(current, r):
    drop = mul(current, r)
    return drop, mul(current, drop)


def startup(cap, v):
    return mul(mul(cap, mul(v, v)), Band(F(1, 2), F(1, 2)))


def contact(total, n, k, r):
    # Exactly one elevated contact. Conserve total and redistribute remainder.
    total, k, r = map(lambda v: F(str(v)), [total, k, r])
    need(type(n) == int and 1 <= k <= n and min(total, r) >= 0, "sharing")
    peak = k * total / n
    other = (total - peak) / (n - 1) if n > 1 else F(0)
    return dict(
        peak_A=peak,
        other_A=other,
        peak_V=peak * r,
        peak_W=peak**2 * r,
        total_W=(peak**2 + (n - 1) * other**2) * r,
    )


def solve(nodes, state, choices=None, mode="SENSITIVITY", verified=None):
    """One upstream owner per node per run. Series blocks specify load-side voltage."""
    need(mode in ("SENSITIVITY", "VERIFIED") and state, "scenario")
    choices = choices or {}
    d = {r["id"]: r for r in nodes}
    need(len(d) == len(nodes) and len(d) > 0, "duplicate id")
    all_edges = {}
    parent = {}
    consumers = set()
    active = set()
    for k, row in d.items():
        kind = row["kind"]
        need(kind in ["source", "series", "converter", "load", "bus"], "kind")
        need(
            not re.search(r"SYS_VIN_SV|SAFE_3V3", str(row), re.I),
            "commercial exclusion",
        )
        options = row.get("parents", [])
        need(
            isinstance(options, list)
            and (kind == "source") == (not options)
            and len(set(options)) == len(options),
            "supply count",
        )
        need(all(a in d and d[a]["kind"] != "load" for a in options), "orphan")
        all_edges[k] = options
        if kind == "load":
            need(
                row.get("consumer") and row["consumer"] not in consumers,
                "duplicate consumer",
            )
            consumers.add(row["consumer"])
        if "states" in row:
            need(isinstance(row["states"], list) and row["states"], "state list")
        if state in row.get("states", [state]):
            active.add(k)
            if options:
                source = choices.get(k, options[0] if len(options) == 1 else None)
                need(source in options, "select exactly one input")
                parent[k] = source
    order = list(TopologicalSorter(all_edges).static_order())
    need(active and set(parent.values()) <= active, "inactive parent or unknown state")
    need(set(choices) <= set(parent), "unused selector")
    # Ideal buses inherit the actual parent voltage. They cannot silently regulate.
    voltage = {}
    for k in order:
        if k not in active:
            continue
        row = d[k]
        v = value(row.get("voltage"), "V", mode, verified)
        if v is not None:
            need(v.lo > 0, "nonpositive source")
        if row["kind"] in {"load", "bus"}:
            upstream = voltage[parent[k]]
            if v is not None and upstream is not None:
                need(v == upstream, "rail mismatch")
            v = upstream
        voltage[k] = v
    results = {}
    for k in reversed(order):
        if k not in active:
            continue
        row = d[k]
        kind = row["kind"]

        def q(name, unit):
            return value(row.get(name), unit, mode, verified)

        v = voltage[k]
        up = voltage[parent[k]] if k in parent else None
        load = add(*(results[j]["input_W"] for j, a in parent.items() if a == k))
        loss = iq = energy = Z
        drop = required = None
        if kind == "load":
            need(not ("power" in row and "current" in row), "duplicate power")
            load = q("power", "W") if "power" in row else mul(v, q("current", "A"))
            if "delta" in row or "duration" in row:
                increment = mul(v, q("delta", "A"))
                duration = q("duration", "s")
                need(duration is None or duration.lo > 0, "duration")
                energy = mul(increment, duration)
                load = add(load, increment)
            if "cap" in row or "charge_time" in row:
                need(
                    "delta" not in row and "duration" not in row,
                    "use separate transient or charge case",
                )
                energy = startup(q("cap", "F"), v)
                time = q("charge_time", "s")
                if time is not None:
                    need(time.lo > 0, "charge time")
                load = add(load, div(energy, time))
        elif kind == "converter":
            policy = row.get("iq_policy")
            need(policy in ["INCLUDED", "SEPARATE"], "declare Iq treatment")
            if policy == "INCLUDED":
                need("iq" not in row, "double counted Iq")
            else:
                iq = mul(up, q("iq", "A"))
            _, loss = conversion(load, q("eta", "ratio"))
        elif kind == "series":
            drop, loss = wiring(div(load, v), q("resistance", "ohm"))
            required = add(v, drop)
        demand = add(load, loss, iq)
        current = div(demand, v if kind == "source" else up)
        if kind == "series":
            current = div(load, v)
        headroom = "UNKNOWN"
        if required is not None and up is not None:
            headroom = (
                "DEFICIT"
                if up.hi < required.lo
                else (
                    "EXCESS"
                    if up.lo > required.hi
                    else "MATCH" if up == required else "OVERLAP"
                )
            )
            if headroom != "MATCH":
                demand = None
        if kind == "series" and up is None:
            demand = None
        results[k] = dict(
            output_W=load,
            input_W=demand,
            loss_W=loss,
            iq_W=iq,
            input_A=current,
            drop_V=drop,
            required_upstream_V=required,
            headroom=headroom,
            limit=check_limit(current, q("limit", "A")),
            event_J=energy,
        )
    return results
