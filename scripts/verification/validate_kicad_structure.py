#!/usr/bin/env python3
"""Check the intentionally unelectrified A07-P baseline. Run native ERC/DRC separately."""

import argparse
import json
import re
import sys
from pathlib import Path, PureWindowsPath
from uuid import UUID

CAD = Path(__file__).resolve().parents[2] / "hardware/kicad"
PROJECT = "ORION-X64"
ROOT = PROJECT + ".kicad_sch"
# Each row is one group, in the owner's subsystem order.
GROUPS = (
    "Module_Connector Module_Power Module_Control Reset_Recovery Boot_Configuration",
    "DC_Input Input_Protection Main_Power Peripheral_Power Auxiliary_Power Power_Sequencing Power_Monitoring",
    "PCIe_Clocking PCIe_Expansion NVMe_M2 Wireless_M2",
    "Ethernet_PHY Ethernet_Connector",
    "USB_Architecture USB_Type_C USB_Power_Delivery USB_Hub USB_Type_A USB_Recovery",
    "DisplayPort MIPI_CSI Camera_Power",
    "CAN_Interfaces RS485 UART SPI I2C GPIO_Expansion",
    "Audio SD_Card RTC Debug_JTAG Fan_Control Temperature_Monitoring Status_Indicators Test_Points",
)
TOKEN = re.compile(r'\s+|[()]|"(?:\\.|[^"\\])*"|[^\s()"]+')
COMMON = {"version", "generator", "generator_version", "paper", "title_block"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_tree(path, kind, version):
    """Read one native S-expression, keeping quoted strings separate from delimiters."""
    source = path.read_text(encoding="utf-8")
    stack = [[]]
    pos = 0
    for match in TOKEN.finditer(source):
        require(match.start() == pos, f"{path.name}: malformed token at {pos}")
        pos = match.end()
        token = match.group()
        if token == "(":
            stack.append([])
        elif token == ")":
            require(len(stack) > 1 and stack[-1], f"{path.name}: unmatched or empty list")
            child = stack.pop()
            stack[-1].append(child)
        elif not token.isspace():
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    require(pos == len(source) and len(stack) == len(stack[0]) == 1, f"{path.name}: invalid tree")
    tree = stack[0][0]
    require(tree[0] == kind and value(tree, "version") == version, f"{path.name}: format")
    return tree


def fields(tree, tag):
    return [x for x in tree[1:] if isinstance(x, list) and x[0] == tag]


def one(tree, tag):
    matches = fields(tree, tag)
    require(len(matches) == 1, f"{tree[0]} requires exactly one {tag}")
    return matches[0]


def value(tree, tag):
    return one(tree, tag)[1]


def allowed(tree, tags):
    for item in tree[1:]:
        require(isinstance(item, list) and item[0] in tags, f"Unexpected {tree[0]} item {item[0]}")


def check_paths(obj):
    if isinstance(obj, dict):
        for item in obj.values():
            check_paths(item)
    elif isinstance(obj, list):
        # Schematic instance paths are UUID chains, checked during traversal.
        if obj and obj[0] == "path":
            return
        for item in obj:
            check_paths(item)
    elif isinstance(obj, str):
        path = PureWindowsPath(obj)
        require(not (path.root or path.drive or ".." in path.parts or "\\" in obj),
                f"Nonportable path {obj}")


def check_title(tree, identity):
    block = one(tree, "title_block")
    expected = {"title": "NVIDIA Jetson AGX Orin 64GB Carrier Board", "company": PROJECT,
                "date": "2026-12-25", "rev": "REV-A"}
    for tag, text in expected.items():
        require(value(block, tag) == text, f"{identity}: incorrect {tag}")
    comments = {c[1]: " ".join(c[2].split()) for c in fields(block, "comment")}
    require(comments == {"1": "Designer ABDERRAHIM AKABL", "2": "PRELIMINARY",
                         "3": "Platform Jetson AGX Orin 64GB", "4": identity},
            f"{identity}: incomplete title block")
    require(one(tree, "paper")[1:] in (["A3"], ["A4"]), f"{identity}: landscape required")


def check_libraries(cad):
    for kind, suffix in (("sym", "symbols/ORION-X64.kicad_sym"),
                         ("fp", "footprints/ORION-X64.pretty")):
        table = read_tree(cad / f"{kind}-lib-table", kind + "_lib_table", "7")
        lib = one(table, "lib")
        uri = value(lib, "uri")
        require(value(lib, "name") == PROJECT and value(lib, "type") == "KiCad"
                and not fields(lib, "disabled"), f"Invalid {kind} library")
        require(uri == "${KIPRJMOD}/libraries/" + suffix, f"Unexpected URI {uri}")
        path = cad / uri.split("/", 1)[1]
        require(path.resolve().is_relative_to(cad), f"External library {path}")
        if kind == "sym":
            symbols = read_tree(path, "kicad_symbol_lib", "20251024")
            allowed(symbols, {"version", "generator", "generator_version"})
        else:
            require(path.is_dir() and not any(path.glob("*.kicad_mod")), "Expected empty .pretty")
    require((cad / "libraries/3dmodels").is_dir(), "Missing 3D model directory")


def validate(cad):
    cad = cad.resolve()
    config = json.loads((cad / (PROJECT + ".kicad_pro")).read_text(encoding="utf-8"))
    check_paths(config)
    require(config["meta"]["filename"] == PROJECT + ".kicad_pro", "Project filename")
    require(config["meta"]["version"] == 3, "Project version")
    check_libraries(cad)
    board = read_tree(cad / (PROJECT + ".kicad_pcb"), "kicad_pcb", "20260206")
    allowed(board, COMMON | {"general", "layers", "setup", "embedded_fonts"})
    for tag in ("general", "layers", "setup"):
        one(board, tag)
    check_paths(board)
    check_title(board, "PCB / Carrier board")

    files = {f: read_tree(f, "kicad_sch", "20260306") for f in cad.rglob("*.kicad_sch")}
    require(cad / ROOT in files, f"Missing {ROOT}")
    root = files[cad / ROOT]
    root_id = value(root, "uuid")
    require(config["schematic"]["top_level_sheets"] ==
            [{"filename": ROOT, "name": PROJECT, "uuid": root_id}], "Project root mismatch")
    instance = one(one(root, "sheet_instances"), "path")
    require(instance[1] == "/" and value(instance, "page") == "1" and value(root, "paper") == "A3",
            "Root must be A3 page 1")
    notes = {t[1] for t in fields(root, "text")}
    require({"PRELIMINARY PROJECT STRUCTURE", "ELECTRICAL IMPLEMENTATION PENDING",
             "NOT APPROVED FOR MANUFACTURING"} <= notes, "Missing root warning")

    ids, names, active, visited = set(), set(), set(), set()
    pages = {1: ROOT}
    index = {root_id: "Root"}
    expected = {}
    number = 0
    for group, row in enumerate(GROUPS, 1):
        expected[group] = set()
        for stem in row.split():
            number += 1
            expected[group].add(f"{number:02}_{stem}.kicad_sch")

    def visit(path, ancestry, identity):
        require(path in files, f"Missing child {path}")
        require(path not in active, f"Hierarchy cycle at {path}")
        require(path not in visited, f"Repeated child {path}")
        active.add(path)
        visited.add(path)
        tree = files[path]
        check_paths(tree)
        require(path.parent == (cad if path.name == ROOT else cad / "sheets"),
                f"Unexpected sheet directory {path}")
        allowed(tree, COMMON | {"uuid", "lib_symbols", "sheet_instances", "sheet", "text", "polyline"})
        require(one(tree, "lib_symbols") == ["lib_symbols"], f"{path.name}: cached symbols")
        check_title(tree, identity)
        for item in [tree] + fields(tree, "sheet") + fields(tree, "text") + fields(tree, "polyline"):
            uid = UUID(value(item, "uuid"))
            require(uid.int and uid not in ids, f"{path.name}: duplicate or nil UUID {uid}")
            ids.add(uid)

        children, boxes, pending = set(), [], []
        for sheet in fields(tree, "sheet"):
            require(not fields(sheet, "pin"), f"{path.name}: unexpected hierarchical pin")
            props = {p[1]: p[2] for p in fields(sheet, "property")}
            name, ref = props["Sheetname"], props["Sheetfile"]
            target = (path.parent / ref).resolve()
            require(target.is_relative_to(cad), f"External sheet {ref}")
            require(name.strip() and name.casefold() not in names, f"Duplicate or blank name {name}")
            names.add(name.casefold())
            uid = value(sheet, "uuid")
            index[uid] = name
            project = one(one(sheet, "instances"), "project")
            link = one(project, "path")
            require(project[1] == PROJECT and link[1] == ancestry, f"{ref}: stale instance path")
            page = int(value(link, "page"))
            require(page not in pages, f"Duplicate page {page}")
            pages[page] = target.name
            x, y = map(float, one(sheet, "at")[1:])
            w, h = map(float, one(sheet, "size")[1:])
            for a, b, c, d in boxes:
                require(x >= c or y >= d or x+w <= a or y+h <= b, f"{ref}: overlapping sheets")
            max_x, max_y = (420, 297) if value(tree, "paper") == "A3" else (297, 210)
            require(min(w, h) > 0 and 12 < x < x+w < max_x-12 and 12 < y < y+h < max_y-12,
                    f"{ref}: sheet outside frame")
            boxes.append((x, y, x+w, y+h))
            code = target.stem.split("_")[0]
            if code.isdigit():
                code = "S" + code
            pending.append((target, ancestry + "/" + uid, f"{code} / {name}"))
            children.add(target.name)

        for child in pending:
            visit(*child)

        if path == cad / ROOT:
            require(len(children) == 8 and {n.split("_")[0] for n in children} ==
                    {f"G{i:02}" for i in expected}, "Expected groups G01 to G08")
        elif path.name.startswith("G"):
            require(children == expected[int(path.stem[1:3])], f"{path.name}: wrong subsystem list")
        else:
            labels = {t[1] for t in fields(tree, "text")}
            require(not children and {"OBJECTIVE", "DEPENDENCIES", "REFERENCES", "TASKS",
                                       "VERIFICATION"} <= labels, f"{path.name}: subsystem structure")
        active.remove(path)

    visit(cad / ROOT, "/" + root_id, "INDEX / Carrier board hierarchy")
    require(visited == files.keys(), f"Orphaned sheets {files.keys() - visited}")
    require(set(pages) == set(range(1, 51)), "Expected pages 1 through 50")
    require(len(config["sheets"]) == 50 and dict(config["sheets"]) == index, "Project sheet index")
    return {"pages": len(pages), "groups": len(GROUPS), "subsystems": number,
            "unique_uuids": len(ids), "local_libraries": ["symbols", "footprints"],
            "empty_board": True, "electrical_content": False, "status": "PASS"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?", default=CAD)
    try:
        print(json.dumps(validate(parser.parse_args().directory), indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        sys.exit(f"A07-P structural check failed: {error}")
