"""Independent C02-S schematic examples and acceptance oracles, no production parts."""
import argparse
import itertools
import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


# Intent, source diagnostic, XML topology, ERC rule or clean, policy diagnostic.
# ERC cases include native behavior frozen from exploratory runs.
ORACLE = """Isolated terminal|-|single|clean|-
Prohibited wire|FORBIDDEN_CONNECTION|joined|clean|FORBIDDEN_CONNECTION
Label only|FORBIDDEN_CONNECTION|single|isolated_pin_label|FORBIDDEN_CONNECTION
Junction attached|FORBIDDEN_CONNECTION|joined|clean|FORBIDDEN_CONNECTION
Direct pin contact|FORBIDDEN_CONNECTION|joined|clean|FORBIDDEN_CONNECTION
Mandatory supply marked unused|MANDATORY_MARKER|single|clean|MANDATORY_MARKER
Connected marker|CONNECTED_MARKER|joined|no_connect_connected|CONNECTED_MARKER
Nearby orphan marker|ORPHAN_MARKER|single|no_connect_dangling|ORPHAN_MARKER
Hidden supply|HIDDEN_PIN|single|power_pin_not_driven|HIDDEN_PIN
Stacked terminals|STACKED_PIN|joined|lib_symbol_mismatch|STACKED_PIN
Type change|TYPE_CHANGE|single|clean|-
Contact renumbered|MISSING_CONTACT|single|lib_symbol_mismatch|-
Omitted contact|MISSING_CONTACT|single|lib_symbol_mismatch|-
Duplicate pin number|DUPLICATE_NUMBER|duplicate|duplicate_pins|DUPLICATE_TERMINAL
Valid series path|-|series|clean|-
Resistor missing|MISSING_RESISTOR|joined|clean|MISSING_RESISTOR
Wrong resistance|RESISTANCE|series|clean|RESISTANCE
Bypass|RESISTOR_BYPASS|joined|clean|RESISTOR_BYPASS
Crossing without junction|-|cross|clean|-
Junction crossing|-|joined|clean|-
Horizontal reflection|-|joined|clean|-
Vertical reflection|-|joined|clean|-
Quarter turn|-|joined|clean|-
Two-level hierarchy|FORBIDDEN_CONNECTION|joined|clean|FORBIDDEN_CONNECTION
Repeated instance|-|repeat|clean|-
Global scope|-|joined|clean|-
Separate local scope|-|repeat|clean|-
Severity downgrade|ERC_CONFIGURATION_DIFFERENCE|single|pin_not_connected|-
Declared exclusion|ERC_CONFIGURATION_DIFFERENCE|single|pin_not_connected|-
Stale report|STALE_EVIDENCE|single|clean|-
Changed approved definition|PIN_RENAMED|single|clean|-
NC wire lost in XML|FORBIDDEN_CONNECTION|split|no_connect_connected|FORBIDDEN_CONNECTION
Bus boundary|UNSUPPORTED_FEATURE|single|wire_dangling|-
Two units and common graphics|-|joined|clean|-
Alternate override|ALTERNATE_SELECTED|single|clean|-
Ground marked unused|MANDATORY_MARKER|single|clean|MANDATORY_MARKER
Mandatory signal marker|MANDATORY_MARKER|single|clean|MANDATORY_MARKER
Repeated marker|MULTIPLE_MARKERS|single|clean|MULTIPLE_MARKERS
Wrong destination|WRONG_DESTINATION|series|clean|WRONG_DESTINATION
Unapproved driver|FORBIDDEN_DRIVER|joined|clean|FORBIDDEN_DRIVER
Blocked direction|DIRECTION_OVERRIDE|joined|clean|DIRECTION_OVERRIDE
Disabled mode|HELD_CONNECTION|joined|clean|HELD_CONNECTION
Local equal labels|-|joined|clean|-
T branch|-|joined|clean|-
Library substitution|LIBRARY_SUBSTITUTION|single|clean|-
Marker and label|CONNECTED_MARKER|single|clean|CONNECTED_MARKER
Independent power names|-|power|power_pin_not_driven|-
Optional unused|-|single|clean|-
Half turn|-|joined|clean|-
Three quarter turn|-|joined|clean|-
Additional pin|ADDITIONAL_CONTACT|split|lib_symbol_mismatch|-
Selected wrong unit|UNIT_SELECTION|single|missing_unit|-
Grounded reserved contact|FORBIDDEN_CONNECTION|joined|clean|FORBIDDEN_CONNECTION
Internal link requires review|INTERNAL_PATH|joined|clean|INTERNAL_PATH
Unsplit branch|UNSPLIT_BRANCH|branch|unconnected_wire_endpoint|-
Common physical pin|-|common|clean|-
Mirrored quarter turn|-|joined|clean|-""".splitlines()


def expected(n):
    intent, rule, xml, erc, policy = ORACLE[n-1].split("|")
    return dict(fixture_id=f"F{n:02}", engineering_intent=intent, expected_native_behavior="LOAD",
                expected_source_result="CLEAR" if rule == "-" else "FINDING", expected_netlist_result=xml,
                expected_erc_result=erc, expected_policy_result=policy, expected_diagnostic=rule)


def uid(i):
    return str(uuid.UUID(int=i))


def pos(x, y):
    return f"{x*2.54:.5f} {y*2.54:.5f}"


def prop(name, value):
    return f'(property "{name}" "{value}" (at 0 0 0) (effects (font (size 1.27 1.27))))'


def definition(kind, rows, prefix=""):
    parts = {}
    for num, x, y, typ, unit, name, flag in rows:
        extra = {"hide": "(hide yes)", "alt": '(alternate "FORCE" output line)'}.get(flag, "")
        parts.setdefault(unit, []).append(f'''(pin {typ} line (at {pos(x,y)} 0) (length 2.54) {extra}
          (name "{name}" (effects (font (size 1 1)))) (number "{num}" (effects (font (size 1 1)))))''')
    if kind == "Dual":
        parts.setdefault(0, []).extend(["(rectangle (start -1 -1) (end 1 1) (stroke (width 0) (type default)) (fill (type none)))"])
    groups = " ".join(f'(symbol "{kind}_{u}_1" {" ".join(p)})' for u,p in parts.items())
    power = "(power)" if kind == "Supply" else ""
    return f'''(symbol "{prefix}{kind}" {power} (in_bom yes) (on_board yes)
        {prop("Reference", "#PWR" if power else "X")} {prop("Value", kind)} {groups})'''


def make(d, n):
    d.mkdir()
    counter = itertools.count(100)
    def tag():
        return f'(uuid "{uid(next(counter))}")'

    standard = ("1", 0, 0, "passive", 1, "TEST", "")
    approved = {"Point": [standard], "R": [standard, ("2", 10, 0, "passive", 1, "END", "")],
                "Source": [("1", 0, 0, "output", 1, "DRIVE", "")]}
    if n in (21,22,23,49,50,57):
        approved["Point"] = [("1", 3, 2, "passive", 1, "TEST", "")]
    if n in (10,13):
        approved["Point"] = approved["R"]
    if n in (34,52,56):
        approved["Dual"] = [standard, ("2", 0, 0, "passive", 2, "END", "")]
    if n == 56:
        approved["Dual"].append(("3", 0, 5, "passive", 0, "COMMON", ""))
    if n in (1,32):
        approved["Point"] = [("1", 0, 0, "no_connect", 1, "TEST", "")]
    if n == 35:
        approved["Point"] = [(*standard[:-1], "alt")]
    if n == 47:
        approved["Supply"] = [("1", 0, 0, "power_in", 1, "VTEST", "")]
    local = dict(approved)
    if n == 9:
        local["Point"] = [("1", 0, 0, "power_in", 1, "TEST", "hide")]
    if n in (10,14,51):
        local["Point"] = [standard, ("1" if n == 14 else "2", 0 if n == 10 else 10, 0, "passive", 1, "END", "")]
    if n == 11:
        local["Point"] = [("1", 0, 0, "output", 1, "TEST", "")]
    if n == 12:
        local["Point"] = [("9", *standard[1:])]
    if n == 13:
        local["Point"] = [standard]
    if n == 31:
        approved["Point"] = [(*standard[:5], "CHANGED", "")]
    if n == 45:
        local["Other"] = approved["Other"] = [standard]
    lib = " ".join(definition(k, rows) for k, rows in approved.items())
    (d/"Lab.kicad_sym").write_text(f'(kicad_symbol_lib (version 20251024) (generator "fixture") {lib})')
    (d/"sym-lib-table").write_text('(sym_lib_table (version 7) (lib (name "Lab") (type "KiCad") '
                                    '(uri "${KIPRJMOD}/Lab.kicad_sym") (options "") (descr "")))')
    project = {}
    if n == 28:
        project = {"erc": {"rule_severities": {"pin_not_connected": "warning"}}}
    if n == 29:
        project = {"erc": {"erc_exclusions": [f"pin_not_connected|5080000|5080000|{uid(100)}|{uid(0)}|{uid(0)}|{uid(0)}"]}}
    (d/"test.kicad_pro").write_text(json.dumps(project))
    rule = {"rules": []}
    spec = {"library": "Lab:Point", "pins": {"1": rule}}
    if n in (1,2,3,4,5,24,32,46,53):
        rule["rules"] = ["MUST_REMAIN_UNCONNECTED"]
    if n in (6,36,37):
        rule.update(rules=[{6:"MUST_CONNECT_SUPPLY",36:"MUST_CONNECT_GROUND",37:"MUST_CONNECT"}[n]],
                    destination="GND" if n == 36 else "VTEST")
    if n in (15,16,17,18,39):
        rule.update(rules=["MUST_CONNECT_THROUGH_COMPONENT"], destination="GND")
    if n == 40:
        rule["forbid_drive"] = True
    if n == 41:
        rule.update(type="input", rules=["ELECTRICAL_BLOCKED"])
    if n == 42:
        rule["rules"] = ["REVIEW_HOLD", "FIRMWARE_DEPENDENT", "MODE_DEPENDENT", "CONDITIONAL_CONNECTION"]
    if n == 54:
        rule["rules"] = ["INTERNAL_CONNECTION"]
    if n == 48:
        rule["rules"] = ["OPTIONAL_CONNECTION"]
    if n in (34,52,56):
        spec.update(library="Lab:Dual", pins={}, units=[1] if n == 52 else [1,2])
    policy = {"symbols": {"X1":spec} if rule["rules"] or n in (34,40,45,52) else {},
              "resistors":["Lab:R"], "erc":{}}
    (d/"policy.json").write_text(json.dumps(policy))
    (d/"expected.json").write_text(json.dumps(expected(n), indent=2))
    root = "/"+uid(1)

    def component(ref, x, y, kind="Point", unit=1, orient="", angle=0, value=None, paths=None):
        inst = " ".join(f'(path "{p}" (reference "{r}") (unit {unit}))' for p,r in (paths or [(root,ref)]))
        alt = '(alternate "FORCE")' if n == 35 else ""
        pins = " ".join(f'(pin "{row[0]}" {tag()} {alt})' for row in local[kind] if row[4] in (0,unit))
        return f'''(symbol (lib_id "Lab:{kind}") (at {pos(x,y)} {angle}) {orient} (unit {unit})
            (in_bom yes) (on_board yes) (dnp no) {tag()} {prop("Reference",ref)} {prop("Value",value or kind)}
            {pins} (instances (project "test" {inst})))'''

    def wire(a,b,c,e,kind="wire"):
        return f'({kind} (pts (xy {pos(a,b)}) (xy {pos(c,e)})) (stroke (width 0) (type default)) {tag()})'

    def label(x,y,name="TEST",kind="label"):
        shape = "" if kind=="label" else "(shape bidirectional)"
        return f'({kind} "{name}" {shape} (at {pos(x,y)} 0) (effects (font (size 1 1))) {tag()})'

    def nc(x=20,y=20):
        return f'(no_connect (at {pos(x,y)}) {tag()})'

    def junction(x,y):
        return f'(junction (at {pos(x,y)}) (diameter 0) (color 0 0 0 0) {tag()})'

    def sheet(index, file, x, path, port=False):
        pin = f'(pin "LINK" bidirectional (at {pos(x,20)} 180) (effects (font (size 1 1))) {tag()})' if port else ""
        return f'''(sheet (at {pos(x,15)}) (size 25.4 25.4)
          (uuid "{uid(index)}") {prop("Sheetname","Child"+str(index))} {prop("Sheetfile",file+".kicad_sch")}
          {pin} (instances (project "test" (path "{path}" (page "{index}")))))'''

    def save(file, index, body):
        embedded = " ".join(definition(k,rows,"Lab:") for k,rows in local.items() if f'"Lab:{k}"' in body)
        page = '(sheet_instances (path "/" (page "1")))' if index==1 else ""
        (d/(file+".kicad_sch")).write_text(f'''(kicad_sch (version 20260306) (generator "fixture")
            (uuid "{uid(index)}") (paper "A4") (lib_symbols {embedded}) {body} {page})''')

    if n in (21,22,23,49,50,57):
        # Hand-calculated targets for local endpoint (3,2), unrelated to engine math.
        tx,ty,angle,flip = {21:(17,18,0,"y"),22:(23,22,0,"x"),23:(18,17,90,""),
                            49:(17,22,180,""),50:(22,23,270,""),57:(22,17,90,"y")}[n]
        body = component("X1",20,20,orient=f"(mirror {flip})" if flip else "",angle=angle)
        body += wire(tx,ty,40,ty)+component("X2",40,ty,"Source")
    elif n in (25,26,27):
        body = sheet(2,"child",20,root)+sheet(3,"child",40,root)
        child = component("X1",20,20,paths=[(root+"/"+uid(2),"X1"),(root+"/"+uid(3),"X2")])
        child += label(20,20,"BUSY","global_label" if n==26 else "label")
        child += component("X3",30,20,paths=[(root+"/"+uid(2),"X3"),(root+"/"+uid(3),"X4")])
        save("child",10,child+wire(20,20,30,20))
    elif n in (34,52,56):
        body = component("X1",20,20,"Dual",2)
        body += component("X1",30,20,"Dual")+wire(20,20,30,20) if n in (34,56) else nc()
        if n == 56:
            body += wire(20,15,30,15)
    else:
        body = component("X1",20,20,"Other" if n == 45 else "Point")
        if n in (2,4,7,16,32,40,41,42,44,53,54,55):
            body += wire(20,20,40,20)+component("X2",40,20,"Source" if n==40 else "Point")
            if n == 4:
                body += junction(20,20)+wire(20,20,20,30)+component("X3",20,30)
            if n == 7:
                body += nc()
            if n in (16,53):
                body += label(40,20,"GND")
            if n in (44,55):
                if n == 44:
                    body += junction(30,20)
                body += wire(30,20,30,30)+component("X3",30,30)
        elif n in (3,46):
            body += label(20,20)+(nc() if n==46 else "")
        elif n == 5:
            body += component("X2",20,20)
        elif n in (6,11,12,13,30,31,35,36,37,38,45,48):
            body += nc()+(nc() if n==38 else "")
        elif n == 8:
            body += nc(21,20)
        elif n in (15,17,18,39):
            body += wire(20,20,30,20)+component("R1",30,20,"R",value="10k" if n==17 else "0R")
            body += wire(40,20,50,20)+component("X2",50,20)+label(50,20,"BAD" if n==39 else "GND")
            if n==18:
                body += wire(30,20,40,20)
        elif n in (19,20):
            body += component("X2",40,20)+component("X3",30,10)+component("X4",30,30)
            body += wire(20,20,40,20)+wire(30,10,30,30)+(junction(30,20) if n==20 else "")
        elif n==24:
            middle = root+"/"+uid(2)
            body += wire(20,20,30,20)+sheet(2,"middle",30,root,True)
            save("middle",10,label(20,20,"LINK","hierarchical_label")+wire(20,20,30,20)+sheet(3,"leaf",30,middle,True))
            save("leaf",11,label(20,20,"LINK","hierarchical_label")+component("X2",20,20,paths=[(middle+"/"+uid(3),"X2")]))
        elif n==33:
            body += nc()+wire(30,30,40,30,"bus")+f'(bus_entry (at {pos(32,30)}) (size 2.54 2.54) {tag()})'
        elif n==43:
            body += label(20,20)+component("X2",40,20)+label(40,20)
        elif n==47:
            body += component("#PWR01",20,20,"Supply",value="VTEST")+component("X2",40,20)
            body += component("#PWR02",40,20,"Supply",value="VTEST")
    save("test",1,body)


def generate(out):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("Keep fixtures outside the checkout")
    out.mkdir(mode=0o700, parents=True)
    for n in range(1,len(ORACLE)+1):
        make(out/f"F{n:02}", n)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    generate(cli.parse_args().out)
