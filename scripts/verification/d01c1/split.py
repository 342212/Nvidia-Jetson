"""D01-C1 revision 1. Static split challenges at module pads. No approved current ratings."""

from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys, csv


def array(i, n, k, r):
    if not (i >= 0 and n >= 2 and 1 <= k < n and r > 0):
        raise ValueError("current distribution")
    peak = i * k / n
    other = (i - peak) / (n - 1)
    return peak, r * (peak**2 + (n - 1) * other**2)


def interval(p, vh, vm, k, nr, caps=(None, None, None)):
    """Illustrative comparison windows. Null caps mean unknown, never infinity."""
    if p <= 0 or vh <= vm or vm <= 0 or k < 1 or nr < 2:
        raise ValueError("invalid rail model")
    if None in caps:
        return None
    h, m, g = caps
    if min(caps) <= 0:
        raise ValueError("current")
    lo = max(0, 1 - vm * m / p, (1 / vm - g / p) / (1 / vm - 1 / vh))
    hi = min(1, vh * h / p)
    if hi <= 0 or lo >= 1 or lo > hi:
        return ()
    return lo, hi


def calc(p, alpha, vh, vm, k, nr, r, eh, em):
    if not (
        p > 0
        and 0 < alpha < 1
        and 7 <= vh <= 20
        and F("4.75") <= vm <= F("5.25")
        and 0 < eh <= 1
        and 0 < em <= 1
    ):
        raise ValueError("invalid module input")
    h, m = alpha * p / vh, (1 - alpha) * p / vm
    ph, lh = array(h, 39, k, r)
    pm, lm = array(m, 10, k, r)
    pg, lg = array(h + m, nr, k, r)
    hs = h * vh + lh + lg * h / (h + m)
    ms = m * vm + lm + lg * m / (h + m)
    assert hs + ms == p + lh + lm + lg
    window = interval(p, vh, vm, k, nr, tuple(F(3, 4) * n / k for n in (39, 10, nr)))
    fits = bool(window and window[0] <= alpha <= window[1])
    assert fits == (max(ph, pm, pg) <= F(3, 4))
    return dict(
        P_W=p,
        alpha=alpha,
        HV_V=vh,
        MV_V=vm,
        k=k,
        returns=nr,
        site_ohm=r,
        eta_H=eh,
        eta_M=em,
        HV_A=h,
        MV_A=m,
        return_A=h + m,
        HV_peak_A=ph,
        MV_peak_A=pm,
        return_peak_A=pg,
        contact_W=lh + lm + lg,
        shared_W=lg,
        HV_out_W=hs,
        MV_out_W=ms,
        pair_input_W=hs / eh + ms / em + F(".30"),
        HV_peak_drop_V=r * (ph + pg),
        MV_peak_drop_V=r * (pm + pg),
        fixture_only_lower=window[0] if window else "EMPTY",
        fixture_only_upper=window[1] if window else "EMPTY",
        fixture_screen="WITHIN" if fits else "EXCEEDS",
        simultaneous_operating_alpha="UNKNOWN",
    )


def sweep():
    for p, a, vh, vm, k, nr, r, eff in product(
        (15, 30, 50, 60),
        (".4", ".5", ".6", ".7", ".8", ".9"),
        (7, 12, 20),
        ("4.75", "5", "5.25"),
        ("1", "1.25", "1.5"),
        (10, 20, 40),
        (".03", ".04"),
        ((".85", ".85"), (".9", ".8")),
    ):
        row = calc(*map(F, (p, a, vh, vm, k, nr, r, *eff)))
        yield {i: float(v) if isinstance(v, F) else v for i, v in row.items()}


if __name__ == "__main__":
    it = sweep()
    one = next(it)
    with Path(sys.argv[1]).open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(one), lineterminator="\n")
        writer.writeheader()
        writer.writerow(one)
        writer.writerows(it)
