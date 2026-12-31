"""Validate ordering and conditional holds without enacting any pin-level logic."""

from contracts import A, read, check


def states():
    return read(A / "POWER_SEQUENCE_STATES.csv")


def transitions():
    return read(A / "POWER_SEQUENCE_TRANSITIONS.csv")


def validate(events):
    names = {s["id"] for s in states()}
    check(len({e["id"] for e in events}) == len(events), "duplicate transition")
    graph = {n: set() for n in names}
    profiles = {}
    for e in events:
        a, b = e["start"], e["end"]
        check(
            a in names and b in names and all(e.values()) and e["dependency"] == a,
            "bad transition",
        )
        graph[a].add(b)
        profile = tuple(
            e[k] for k in ["owner", "polarity", "voltage_domain", "topology"]
        )
        signal = e["signal"]
        check(profiles.setdefault(signal, profile) == profile, "owner consistency")
        if signal.startswith("L55"):
            check(
                e["topology"] == "LOW_OR_HIZ_ONLY"
                and e["polarity"] == ("LOW" if signal == "L55" else "RELEASE"),
                "L55",
            )
        if signal == "L52":
            check(
                e["topology"] == "UNVERIFIED" and e["polarity"] == "LOW", "L52 review"
            )
        if a == "HV" and b == "VALID":
            check(
                "HV AND MV" in e["conditions"] and signal == "L55_RELEASE",
                "partial power",
            )
        if a == "VALID" and b == "INIT":
            check(signal == "L54" and e["minimum"] == "50" and e["unit"] == "ms", "L54")
        if a == "MV" and b == "HV":
            check(e["minimum"] == "1" and e["unit"] == "ms", "MV stable")
        if a == "RESTORE" and b in ("STANDBY", "OFF"):
            check("100 mV" in e["conditions"], "rearm")
        if b == "DRAIN" and a != "RESTORE":
            check(
                signal == "L62_OFF"
                and e["polarity"] == "LOW"
                and e["owner"] == "module",
                "wrong CPO",
            )
        if signal in ["L62", "L60"]:
            check(e["basis"] == "FIGURE_REVIEW", "timer hold")
    for k, v in {
        "L54": ("carrier", "HIGH"),
        "L62": ("module", "HIGH"),
        "L60": ("module at startup", "RELEASE"),
        "L54_OFF": ("carrier", "LOW"),
        "L10": ("carrier strap", "LOW"),
        "L55": ("shared low assertion", "LOW"),
        "L55_RELEASE": ("carrier", "RELEASE"),
    }.items():
        check(profiles.get(k, ())[:2] == v, "role or polarity")
    path = "OFF INPUT STANDBY REQUEST MV HV VALID INIT ENABLE RUN".split()
    for n, t in zip(path, path[1:]):
        check(t in graph[n], "startup gap")
        check(not (graph[n] & set(path) - {t}), "startup bypass")
    for n in "SOFT BUTTON FAULT".split():
        check("DRAIN" in graph[n], "missing discharge")
    for n in "BROWN LOSS".split():
        check("FAULT" in graph[n], "lost emergency")
    for n in "INIT ENABLE RUN SC7 RECOVERY".split():
        check({"FAULT", "BROWN", "LOSS"} <= graph[n], "missing asynchronous trip")
    check(
        graph["DRAIN"] == {"BROWN", "LOSS", "RESTORE"}
        and graph["RESTORE"] == {"BROWN", "LOSS", "OFF", "STANDBY"},
        "restart bypass",
    )
    for start in names:
        seen = set()
        todo = [start]
        while todo:
            node = todo.pop()
            if node not in seen:
                seen.add(node)
                todo.extend(graph[node] - seen)
        check("OFF" in seen and (start != "OFF" or seen == names), "unreachable state")
    return len(names), len(events)


if __name__ == "__main__":
    print(validate(transitions()))


def guards(case):
    """Return only applicable numerical constraints, retaining the reference event and usage."""
    check(
        case in {"START", "SOFT", "BUTTON", "FAULT", "RESTORE", "OFF"}, "unknown case"
    )
    return {
        r["id"]: r
        for r in read(A / "POWER_TIMING_GUARDS.csv")
        if case in r["cases"].split()
        and r["usage"] not in {"OBSERVE_ONLY", "AMBIGUOUS"}
    }
