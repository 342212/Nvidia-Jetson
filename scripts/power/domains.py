"""The public CSV is the authored dependency graph, including conceptual load groups."""

from contracts import A, REG, read, check, TopologicalSorter, ROOT

TYPES = set(
    "MANDATORY CONDITIONAL OPTIONAL PROJECT_TARGET REFERENCE_ONLY UNRESOLVED".split()
)


def domains():
    return read(A / "POWER_DOMAIN_REGISTER.csv")


def ancestors(k, d):
    while d[k]["source"] in d:
        k = d[k]["source"]
        yield k


def validate(rows):
    reg = {r["subsystem_id"]: r for r in read(REG)}
    d = {r["id"]: r for r in rows}
    check(len(d) == len(rows) and len(reg) == 41, "duplicate or incomplete")
    links = {}
    seen = set()
    covered = set()
    for k, r in d.items():
        check(all(r.values()) and r["class"] in TYPES, "missing field")
        check(
            "SYS_VIN_SV" not in str(r).upper() and "SAFE_3V3" not in str(r).upper(),
            "industrial",
        )
        p = r["source"]
        check(
            p in d or (k, p) in {("EXT", "EXTERNAL"), ("RTC", "CELL")},
            "missing upstream",
        )
        check(
            r["current"] == "UNKNOWN"
            and r["voltage"]
            == {"HV": "EL012", "MV": "EL013", "RTC": "EL015"}.get(k, "TBD"),
            "unsupported numeric assignment",
        )
        check(r["consumer"] not in seen, "duplicate consumer")
        seen.add(r["consumer"])
        for s in r["sheets"].split():
            check(s in reg and (ROOT / reg[s]["schematic_filename"]).exists(), "sheet")
            covered.add(s)
        links[k] = set() if p not in d else {p}
        for q in r["requires"].split():
            if q != "NONE":
                check(q in d, "unknown prerequisite")
                links[k].add(q)
        if r["stage"] == "SWITCHED":
            check(
                r["enable"] == "CPO_AND_LOCAL"
                and r["shutdown"] == "ISOLATE_BY_CPO_FALL"
                and r["backfeed"] != "NONE",
                "unsafe shutdown",
            )
    check(covered == set(reg), "unmapped sheet")
    list(TopologicalSorter(links).static_order())
    for k, r in d.items():
        states = set(r["states"].split())
        check(
            states <= set("OFF INPUT STANDBY START RUN SC7 STOP FAULT".split()),
            "unknown state",
        )
        for q in links[k]:
            check(states <= set(d[q]["states"].split()), "inactive prerequisite")
        if k not in {
            "EXT",
            "PROTECT",
            "BUS",
            "AO",
            "CTRL",
            "MON",
            "MV",
            "HV",
            "MODULE",
            "RTC",
            "RESET",
            "BOOT",
            "PDSTART",
            "FAN",
            "TEMP",
        }:
            check(r["stage"] == "SWITCHED" and states == {"RUN", "STOP"}, "bypass")
            check("IO" in set(ancestors(k, d)) or k == "IO", "missing IO gate")

    check(
        d["HV"]["requires"] == "MV"
        and d["MV"]["requires"] == "CTRL MON"
        and set(d["MODULE"]["requires"].split()) == {"MV", "MON", "CTRL"}
        and d["MODULE"]["source"] == "HV"
        and d["IO"]["requires"] == "MODULE",
        "startup contract",
    )
    return links


if __name__ == "__main__":
    print(len(validate(domains())), "domains")
