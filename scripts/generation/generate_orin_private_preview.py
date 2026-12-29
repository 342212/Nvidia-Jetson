"""Generate a private inspection project only from the exact C02-B.1 manifest."""
import argparse
import os
from pathlib import Path
import sys
from uuid import uuid5, NAMESPACE_URL

from generate_restricted_preview import box, field, font, mm, text, FLAGS
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"verification"))
import orin_preview_profile as profile
from verify_orin_preview_manifest import guard, load, private, require


def uid(key):
    return str(uuid5(NAMESPACE_URL, "urn:orion:c02b:" + str(key)))


def badge(pin):
    if not pin["hold"]:
        return profile.TAGS[pin["type"]], None
    marker = profile.HOLDS[pin["hold"]]
    if pin["disposition"] == "BLOCKED":
        return marker, "block"
    if pin["quarantine"]:
        return marker, "quarantine"
    return marker, "open" if pin["type"] == "no_connect" else "review"


def inputs(manifest):
    guard()
    units = load(manifest)["units"]
    require(sorted(n for _,row in profile.ROWS for n in row) == list(range(1,31)), "Layout ownership")
    for unit in units:
        for pin in unit["pins"]:
            label, style = badge(pin)
            require(bool(style) == bool(pin["hold"]) and len(label) <= 10, "Missing warning")
    return units


def write_files(raw, files):
    require(set(files) == set(profile.NATIVE), "Unexpected file inventory")
    directory = private(raw, "native", new=True)
    handle = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name, data in files.items():
            fd = os.open(name, os.O_WRONLY | os.O_EXCL | os.O_CREAT | os.O_NOFOLLOW, 0o600, dir_fd=handle)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(data)
    finally:
        os.close(handle)


def layout(units):
    """Size from the longest name and the frozen per-side row and gap schedule."""
    from math import ceil
    longest = max(len(p["name"]) for u in units for p in u["pins"])
    # Reserve 1.2 grid steps per glyph plus offset, clearance and the annotation zone.
    half_width = 20 + ceil(longest * 1.2)
    result = {}
    # C02-C.1 reserves the default A1 worksheet title block below the last column.
    top = 53
    for row, (_, indexes) in enumerate(profile.ROWS):
        heights = []
        for col, i in enumerate(indexes):
            span = max(p["slot"] for p in units[i-1]["pins"])
            half = 12 + span//2
            heights.append(2*half)
            result[i] = (row, 61+108*col, top+half, half_width, half)
        top += max(heights)+16
    require(half_width+4 <= 49 and (top-16)*1.27 < 570, "A1 geometry exceeded")
    return result


def body(u, geom):
    row, _, _, w, h = geom
    count = len(u["pins"])
    restricted = sum(bool(p["hold"]) for p in u["pins"])
    items = [
        box(-w,h,w,-h,width="0.4"),
        box(-w,h,w,h-9,fill=profile.HEADERS[row]),
        box(-w,-h+9,w,-h,fill="237 243 247 1"),
        text(u["ref"]+"  /  "+u["title"],0,h-3,2.1,True),
        text(f"PREVIEW    /    {count} CONTACTS    /    {restricted} RESTRICTED",0,h-7,1.1,True),
        text("    /    ".join(profile.WARNINGS[:2]),0,-h+6.5,1.32,True),
        text("    /    ".join(profile.WARNINGS[2:]),0,-h+2.8,1.24,True),
    ]
    for p in u["pins"]:
        sign = -1 if p["side"] == "left" else 1
        y = h - 12 - p["slot"]
        x = sign*(w+4)
        items.append(f'(pin {p["type"]} line (at {mm(x)} {mm(y)} {0 if x<0 else 180}) '
                     f'(length {mm(4)}) (name "{p["name"]}" {font(1.27)}) (number "{p["id"]}" {font(1.27)}))')
        label, style = badge(p)
        center = sign*10
        if style:
            stroke, fill = profile.PALETTE[style]
            items.append(box(center-8,y+.85,center+8,y-.85,stroke,"0.15",fill))
        items.append(text(label,center,y,1.02,bool(style)))
    return f'(symbol "{profile.PART}_{u["unit"]}_1"\n' + "\n".join(items) + ")"


def instance(unit, geom):
    _, x, y, _, _ = geom
    i = unit["unit"]
    pins = " ".join(f'(pin "{p["id"]}" (uuid "{uid(p["id"])}"))' for p in unit["pins"])
    return (f'(symbol (lib_id "{profile.IDENTITY}") (at {mm(x)} {mm(y)} 0) (unit {i}) {FLAGS} '
            f'(dnp no) (uuid "{uid(i)}") '+field("Reference","U1")+field("Value",profile.VALUE)+pins
            +f'(instances (project "{profile.STEM}" (path "/{uid("root")}" (reference "U1") (unit {i})))))')


def generate(units):
    geom = layout(units)
    core = ('(pin_names (offset 1.27)) '+FLAGS+' '+field("Reference","U")+field("Value",profile.VALUE)
            +field("ki_locked","")+"\n"+"\n".join(body(u,geom[u["unit"]]) for u in units))
    library = f'(kicad_symbol_lib (version 20251024) (generator "c02b") (symbol "{profile.PART}" {core}))\n'
    captions = [(profile.TITLE,15,5.4), ("ORION-X64    /    REV-A    /    "+profile.OWNER,23,2.4),
                (profile.STATUS+"    /    U1    /    699 CONTACTS    /    30 UNITS",29,2.5),
                ("    /    ".join(profile.WARNINGS),36,1.85)]
    for name, row in profile.ROWS:
        _, _, y, _, h = geom[row[0]]
        captions.append((name,y-h-6,2.55))
    captions.append(("CANDIDATE TYPES ONLY    /    QUAR = PINMUX QUARANTINE    /    ALL CONNECTIONS DENIED",451,2.2))
    lines = [f'(text "{label}" (at {mm(331)} {mm(y)} 0) {font(height,True)} (uuid "{uid(label)}"))'
             for label,y,height in captions]
    lines.extend(instance(u,geom[u["unit"]]) for u in units)
    title = (f'(title_block (title "{profile.TITLE}") (rev "REV-A") (company "ORION-X64") '
             f'(comment 1 "{profile.STATUS}") (comment 2 "Designer - {profile.OWNER}"))')
    sch = (f'(kicad_sch (version 20260306) (generator "c02b") (uuid "{uid("root")}") '
           f'(paper "A1") {title} (lib_symbols (symbol "{profile.IDENTITY}" {core}))\n'
           +"\n".join(lines)+'\n(sheet_instances (path "/" (page "1"))))\n')
    return {profile.PROJECT:"{}\n", profile.LIBRARY:library, profile.SHEET:sch,
            "sym-lib-table":profile.TABLE}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("destination")
    args = parser.parse_args()
    from check_orin_private_preview import inspect, preflight
    reviewed = preflight(args.manifest)
    write_files(args.destination, generate(inputs(args.manifest)))
    inspect(args.destination, reviewed)
