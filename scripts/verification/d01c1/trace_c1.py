"""Check the controlled inputs for C1. Read only, no spreadsheet execution or archive extraction."""

import csv, hashlib, io, json, re, sys, tarfile
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / "c1_lock.json").read_text())
DATA = {
    "B32": ("RX", "N", 306, 396),
    "B33": ("RX", "P", 307, 395),
    "G34": ("TX", "N", 354, 398),
    "G35": ("TX", "P", 355, 397),
    "C22": ("RX", "N", 266, 388),
    "C23": ("RX", "P", 267, 387),
    "G22": ("TX", "N", 314, 390),
    "G23": ("TX", "P", 315, 389),
}
AUX = {
    "B36": (175, 208),
    "B37": (166, 207),
    "D48": (262, 221),
    "D49": (263, 220),
    "B9": (169, 206),
    "D9": (160, 205),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def mux_rows(path):
    from lxml import etree

    with ZipFile(path) as z:

        def xml(k):
            return etree.fromstring(
                z.read("xl/" + k + ".xml"),
                etree.XMLParser(resolve_entities=False, no_network=True),
            )

        assert (
            xml("workbook").findall(".//{*}sheet")[2].get("name") == "Jetson_AGX_Orin"
        )
        strings = [
            "".join(t.text or "" for t in r.iter("{*}t")) for r in xml("sharedStrings")
        ]
        rows = {}
        for row in xml("worksheets/sheet3").findall(".//{*}sheetData/{*}row"):
            rows[int(row.get("r"))] = {
                c.get("r").rstrip("0123456789"): (
                    strings[int(v)] if c.get("t") == "s" else v
                )
                for c in row.findall("{*}c")
                if (v := c.findtext("{*}v"))
            }
        return rows


def odb(path):
    with ZipFile(path) as z, tarfile.open(
        fileobj=io.BytesIO(z.read("616-13737-1000-A05.tgz"))
    ) as db:

        def lines(name):
            raw = db.extractfile("142-13737-1000-a05/steps/cad/" + name)
            return raw.read().decode("latin1").splitlines()

        nets = [s.split()[1] for s in lines("eda/data") if s.startswith("NET ")]
        out = {}
        for side in ["top", "bot"]:
            for row in lines(f"layers/comp_+_{side}/components"):
                if row.startswith("CMP "):
                    ref = row.split()[6]
                if row.startswith("TOP ") and ref in {"J3", "J505", "C588", "C589"}:
                    fields = row.split()
                    key = ref, fields[8]
                    assert key not in out
                    out[key] = nets[int(fields[6])]
        return out


def paths():
    sv = Path("/workspace/sv")
    carrier = Path("/workspace/c04b1/Controlled inputs")
    result = {n: sv / f"files/{n}.pdf" for n in ["DG", "DS"]}
    result.update(
        MUX=sv / "files/MUX.xlsm",
        policy=sv / "policy/electrical_policy.csv",
        review=sv / "history/review/independent.json",
    )
    for name in [
        "Concept_schematics.pdf",
        "Allegro_layout_ascii_extract.zip",
        "ValorODB_database.zip",
    ]:
        result[name] = carrier / ("P3737_A05_" + name)
    return result


def check(out):
    import fitz, openpyxl

    p = paths()
    assert {n: sha(path.read_bytes()) for n, path in p.items()} == LOCK["inputs"]
    dg = fitz.open(p["DG"])

    def text(doc, page):
        return " ".join(doc[page - 1].get_text().split())

    assert "5.14 UPHY Configurations" in text(fitz.open(p["DS"]), 40)
    table = text(dg, 51)
    assert "UPHY_RX21/TX21 Lane 3 PCIe x1 (C1), RP" in table
    assert "UPHY_RX1/TX1 Lane 1 USB 3.2 (P1)" in table
    rp = text(dg, 62).split("PCIe Interface C1 (x1)")[1].split("PCIe Interface C4")[0]
    for direction in ["TX", "RX"]:
        assert f"UPHY_{direction}21_P/N (SoC UPHY0 Lane 1)" in rp
    assert "Port #1 on the UPHY_RX1/TX1 pins" in text(dg, 122)
    pin = dg.embfile_get("Jetson_AGX_Orin_Series_Pin_Descriptions.nvxlsx")
    assert sha(pin) == LOCK["embedded"]
    sheet = openpyxl.load_workbook(io.BytesIO(pin), read_only=True, data_only=True)[
        "Jetson_AGX_Orin_DG"
    ]
    pins = dict(enumerate(sheet.values, 1))
    mux = mux_rows(p["MUX"])
    a06 = json.loads(p["review"].read_text())
    with p["policy"].open() as f:
        policy = {r["connector_position"]: r for r in csv.DictReader(f)}
    assert len(policy) == 699 and all(
        r["hardware_release"] == "DENIED" for r in policy.values()
    )
    assert sum(bool(r["isolation"]) for r in policy.values()) == 279
    assert sum(r["pinmux_status"] == "QUARANTINED" for r in policy.values()) == 55
    assert sum(r["module_signal_name"] == "RSVD" for r in policy.values()) == 38
    layout = odb(p["ValorODB_database.zip"])
    sch = fitz.open(p["Concept_schematics.pdf"])
    assert "PCIe x1 C1 to M.2 E" in text(sch, 5) and "UPHY0 PCIe C1" in text(sch, 15)
    with ZipFile(p["Allegro_layout_ascii_extract.zip"]) as z:
        alg = (
            z.read("P3737_A05_Allegro_layout_ascii_extract.alg")
            .decode("latin1")
            .splitlines()
        )
    ascii_rows = {}
    for n, line in enumerate(alg, 1):
        if line.startswith("S!"):
            fields = line.split("!")
            key = tuple(fields[4:6])
            if key in layout:
                assert key not in ascii_rows
                ascii_rows[key] = (n, fields[1], fields[6])
    joined = {}

    def point(ref, no, net):
        k = ref, str(no)
        n, observed, label = ascii_rows[k]
        assert net == observed == layout[k], (k, net, observed, layout[k])
        joined[".".join(k)] = dict(net=net, alg_line=n, pin=label)

    for contact in DATA.keys() | AUX.keys():
        x, y = DATA[contact][2:] if contact in DATA else AUX[contact]
        row = pins[x]
        alias = row[3]
        assert row[2] == mux[y]["A"] == contact
        assert (
            alias
            == mux[y]["B"]
            == a06[contact]["name"]
            == policy[contact]["module_signal_name"]
        )
        assert row[6] == mux[y]["D"] == a06[contact]["soc"]
        if contact in DATA:
            direction, sign = DATA[contact][:2]
            lane = 3 if contact in ("B32", "B33", "G34", "G35") else 1
            assert f"{contact} {alias} HS_UPHY0_L{lane}_{direction}_{sign}" in text(
                dg, 48
            )
            assert row[10] == ("Input" if direction == "RX" else "Output")
            function = (
                f"PEX1_{direction}0{sign}" if lane == 3 else f"USB3_{direction}1{sign}"
            )
            assert mux[y]["G"] == function
            net = f"UPHY0_{direction}3_{sign}" if lane == 3 else alias
            assert net in text(sch, 5)
            point("J3", contact, net)
        else:
            point("J3", contact, layout["J3", contact])
        assert joined["J3." + contact]["pin"] == alias
    for sign, rx, tx, cap in [("P", 41, 35, "C588"), ("N", 43, 37, "C589")]:
        a = "UPHY0_TX3_" + sign
        point("J505", rx, "UPHY0_RX3_" + sign)
        point(cap, 2, a)
        point(cap, 1, a + "_M2E")
        point("J505", tx, a + "_M2E")
        assert all(t in text(sch, 15) for t in (a, a + "_M2E", "UPHY0_RX3_" + sign))
    for contact, no, net in [
        ("B36", 52, "PCIE1_RST_N"),
        ("B37", 53, "PCIE1_CLKREQ_N"),
        ("D48", 49, "UPHY0_SF_PCIE1_CLK_N"),
        ("D49", 47, "UPHY0_SF_PCIE1_CLK_P"),
    ]:
        assert net in text(sch, 15)
        assert joined["J3." + contact]["net"] == net
        point("J505", no, net)
    with out.open("x") as f:
        json.dump(
            dict(
                positions=len(DATA) + len(AUX),
                connections=joined,
                release="DENIED",
                resolution="UNRESOLVED_MAPPING",
            ),
            f,
            indent=2,
            sort_keys=True,
        )
    print(len(joined), "paired connectivity checks, no lane released")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    check(Path(sys.argv[1]))
