"""C03-D. Read-only identity join and independently specified controls."""

import copy, sys, re, tempfile
from pathlib import Path
from physical import (
    IDS,
    NAME,
    ROOT,
    ROWS,
    check,
    db,
    digest,
    footprint,
    load,
    many,
    one,
    orientation,
    read_native,
    rows,
    symbol,
    verify,
    write,
)
from artwork import reference, decode, check_flashes


def records(work):
    pins = symbol(work)
    frozen = load(work / "c02b-manifest-Frozen/manifest.json")
    expected = {r["id"]: r for u in frozen["units"] for r in u["pins"]}
    policy = {
        r["connector_position"]: r
        for r in db(work, "policy/electrical_policy.sqlite", "electrical_policy")
    }
    return pins, expected, policy


def verify_policy(pins, expected, policy):
    check(set(pins) == set(policy) == set(expected) == IDS, "inventory")
    for k, p in policy.items():
        m = expected[k]
        check(pins[k] == p["module_signal_name"] == m["name"], "symbol names")
        check(
            (p["isolation"] or "") == m["hold"]
            and (p["pinmux_status"] == "QUARANTINED") == m["quarantine"]
            and (p["pair_id"] or None) == m["pair"]
            and (p["polarity"] or None) == m["polarity"]
            and p["connection_eligibility"] == m["permission"] == "DENIED",
            "policy",
        )


def join(work, out, ref, dest):
    lib, pcb = read_native(out / "original" / NAME)
    for sites in [footprint(lib), footprint(pcb, True)]:
        verify(sites, ref)
    pins, expected, policy = records(work)
    verify_policy(pins, expected, policy)
    source = "current/hardware/pinmux/connector/orion_connector.sqlite"
    reserved = {
        r["connector_position"]
        for r in db(work, source, "contact_registry")
        if r["reserved_status"] == "RESERVED"
    }
    pairs = db(work, source, "differential_pairs")
    mandatory = {
        r["contact_id"][9:]: r
        for r in db(work, "policy/electrical_policy.sqlite", "mandatory_connections")
    }

    def where(f):
        return {k for k, v in policy.items() if f(v)}

    ground = where(lambda r: r["module_signal_name"] == "GND")
    hv = where(lambda r: r["module_signal_name"] == "SYS_VIN_HV")
    mv = where(lambda r: r["module_signal_name"] == "SYS_VIN_MV")
    check(ground | hv | mv | {"J62"} == set(mandatory), "mandatory")
    for k in ground | hv | mv:
        check(
            mandatory[k]["path"] == "DIRECT" and mandatory[k]["destination"] == pins[k],
            "direct",
        )
    j = mandatory["J62"]
    check(
        (j["path"], j["destination"], j["component"], j["resistance_ohms"])
        == ("SERIES_ONLY", "GND", "RESISTOR", 0),
        "J62",
    )
    check(
        reserved == where(lambda r: r["module_signal_name"] == "RSVD")
        and policy["L53"]["isolation"] == "COMMERCIAL_OPEN",
        "RSVD",
    )
    legacy = where(lambda r: r["isolation"] == "LEGACY_OPEN")
    check(legacy == set("L41 L42 L44 L45 L47 L59".split()), "legacy")
    pairrows = []
    for pair in pairs:
        a, b = [
            pair[n + "_contact"].removeprefix("ORIN-PIN-")
            for n in ("positive", "negative")
        ]
        for k, sign in [(a, "P"), (b, "N")]:
            check(
                policy[k]["pair_id"] == pair["pair_id"]
                and policy[k]["polarity"] == sign
                and ref[k][:2] == sites[k][:2],
                "pair",
            )
        pairrows.append([pair["pair_id"], a, *sites[a][:2], b, *sites[b][:2]])
    check(
        len(pairs) == 93
        and len({k for row in pairrows for k in (row[1], row[4])}) == 186,
        "pairs",
    )
    write(
        dest / "pairs_by_polarity.csv",
        "pair positive px_nm py_nm negative nx_nm ny_nm",
        pairrows,
    )
    data = rows(out / "physical/reference.csv")
    different = {
        r["id"] for r in data if re.sub(r"_\d+$", "", r["allegro"]) != pins[r["id"]]
    }
    check(different == reserved, "reference aliases")
    write(
        dest / "C03D_contact_correspondence.csv",
        "id symbol x_nm y_nm molex_id reserved unit hold quarantine disposition pair polarity permission",
        (
            (
                k,
                pins[k],
                *sites[k][:2],
                ROWS[::-1][ROWS.index(k[0])] + k[1:],
                int(k in reserved),
                p["unit_id"],
                p["isolation"],
                p["pinmux_status"],
                p["review_group"],
                p["pair_id"],
                p["polarity"],
                p["connection_eligibility"],
            )
            for k, p in sorted(policy.items())
        ),
    )
    groups = [
        ("IDs", IDS, 699),
        ("returns", ground, 245),
        ("HV", hv, 39),
        ("MV", mv, 10),
        ("special unit", where(lambda r: r["unit_id"] == "SPECIAL"), 5),
        ("reserved", reserved, 38),
        ("legacy", legacy, 6),
        ("restricted", where(lambda r: bool(r["isolation"])), 279),
        ("quarantined", where(lambda r: r["pinmux_status"] == "QUARANTINED"), 55),
        ("pair endpoints", where(lambda r: bool(r["pair_id"])), 186),
        ("named checks", set("E26 E27 A61 D37 J60 L52 L55 J62 L53".split()), 9),
    ]
    results = []
    for name, keys, n in groups:
        check(len(keys) == n and keys <= set(sites), "category " + name)
        results.append((name, n, len(keys), 0, "DENIED"))
    write(
        dest / "groups.csv",
        "overlapping_group expected matched discrepancies connection",
        results,
    )


def validate(lib, board, pro, pins, expect, policy, ref):
    for sites in (footprint(lib), footprint(board, True)):
        verify(sites, ref)
    setup = one(board, "setup")
    for k in (
        "pad_to_mask_clearance",
        "pad_to_paste_clearance",
        "pad_to_paste_clearance_ratio",
        "solder_mask_min_width",
    ):
        check(not many(setup, k) or one(setup, k) == ["0"], "board settings")
    check(
        pro["board"]["design_settings"]["rule_severities"]
        == {"missing_courtyard": "warning"},
        "project severity",
    )
    verify_policy(pins, expect, policy)


def experiment(work, out, dest):
    recipe = Path(__file__).with_name("expectations.json")
    check(
        digest(recipe)
        == "84580b0c6dd2e18c6d4c79f6fcb118c0844aa2085b855e79bc035d8ced4bfa41",
        "expectations",
    )
    tests = load(recipe)
    ref = reference(out)
    original = out / "original" / NAME
    inputs = (
        *read_native(original),
        load(original / (NAME + ".kicad_pro")),
        *records(work),
    )
    validate(*inputs, ref)
    saved = out / "GUI Test" / NAME
    validate(*read_native(saved), *inputs[2:], ref)
    mask = out / "experiments/delivered/art" / (NAME + "-F_Mask.gbr")
    check_flashes(decode(mask, "Mask", ref), ref, "Mask")
    result = []
    for i, (title, reason) in enumerate(tests.items(), 1):
        lib, board, pro, pins, expected, policy = copy.deepcopy(inputs)
        pads = {p[1]: p for p in many(lib, "pad")}

        def prop(k, name):
            return many(pads[k], name)[0]

        def swap(a, b):
            pads[a][1], pads[b][1] = b, a

        if i == 1:
            swap("A3", "L3")
        if i == 2:
            a, b = [prop(k, "solder_mask_margin") for k in ("F31", "F32")]
            a[1], b[1] = b[1], a[1]
        if i in (3, 4, 10):
            for k in pads:
                p = prop(k, "at")
                if i == 4:
                    p[2] = str(-float(p[2]))
                elif i == 3 or k == "G60":
                    p[1] = f"{(ref[k][0]+1)/1e6:.6f}"
        if i == 5:
            many(one(board, "footprint"), "at")[0].append("90")
        if i in (6, 7):
            pads["F31"].remove(
                prop("F31", "solder_paste_margin" + ("_ratio" if i == 7 else ""))
            )
        if i == 8:
            many(board, "setup")[0].append(["solder_mask_min_width", "0.1"])
        if i == 9:
            swap("L53", "C1")
        if i == 12:
            prop("C23", "at")[1] = "-9.300001"
        if i == 13:
            many(board, "footprint")[0][1] = "OTHER:" + lib[1].split(":")[-1]
        if i == 14:
            pins["E26"], pins["E27"] = pins["E27"], pins["E26"]
        if i == 15:
            policy["A10"]["pinmux_status"] = "UNSELECTED"
        if i == 16:
            policy["J62"]["isolation"], policy["L53"]["isolation"] = (
                policy["L53"]["isolation"],
                policy["J62"]["isolation"],
            )
        if i == 17:
            for k, p in pads.items():
                p[1] = ROWS[::-1][ROWS.index(k[0])] + k[1:]
        if i == 18:
            pro["board"]["design_settings"]["rule_severities"].clear()
        try:
            if i == 11:
                with tempfile.TemporaryDirectory() as folder:
                    f = Path(folder) / "single.gbr"
                    s = mask.read_text()
                    flash = "X71500000Y-82700000D03*"
                    check(s.count(flash) == 1, "flash fixture")
                    f.write_text(s.replace(flash, "D11*\n" + flash + "\nD10*"))
                    check_flashes(decode(f, "Mask", ref), ref, "Mask")
            elif i == 12:
                orientation(footprint(lib), ref)
            else:
                validate(lib, board, pro, pins, expected, policy, ref)
        except ValueError as e:
            if str(e) != reason:
                raise
            result.append([i, title, reason, str(e), "DETECTED"])
        else:
            raise ValueError("false acceptance " + title)
    check(len(result) == 18, "controls")
    write(dest / "controls.csv", "id mutation expected actual verdict", result)


if __name__ == "__main__":
    work, out, dest = [Path(s).resolve() for s in sys.argv[1:]]
    check(not dest.is_relative_to(ROOT), "private only")
    dest.mkdir()
    join(work, out, reference(out), dest)
    experiment(work, out, dest)
