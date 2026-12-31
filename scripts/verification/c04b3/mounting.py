"""Compare tool use, depth attributes, component ownership and chart evidence."""

import json, os, io, zipfile, tarfile, re, hashlib
from pathlib import Path
from PIL import Image, ImageDraw


def strokes(data, region, output):
    # Windowed stroke proof for visual chart transcription only. No CAM interpretation.
    assert "%FSLAX45Y45*%" in data and "%MOMM*%" in data
    left, top, width, height = region
    im = Image.new("L", (width, height), 255)
    draw = ImageDraw.Draw(im)
    x = y = 0
    for line in data.splitlines():
        if not line.startswith(("X", "Y")):
            continue
        pt = x, y
        for a, v in re.findall(r"([XY])(-?\d+)", line):
            if a == "X":
                x = (int(v) * 1e-5 + 160) * 12 - left
            else:
                y = (240 - int(v) * 1e-5) * 12 - top
        if "D01" in line:
            draw.line([pt, (x, y)], fill=0, width=2)
    im.save(output)


def run():
    b, o, w = [Path(os.environ[k]) for k in ("B", "O", "W")]
    c = b / "Controlled inputs"
    axes = {
        k: tuple(v)
        for k, v in json.loads((b / "evidence/drills.json").read_text())["axes"].items()
    }
    stations = set(axes.values())
    assert len(stations) == 4
    files = {}

    def record(n, data):
        files[n] = hashlib.sha256(data).hexdigest()
        return data.decode("latin1").replace("\r", "")

    counts = {}
    with zipfile.ZipFile(next(c.glob("*Gerber*zip"))) as z:
        for name, region in [
            ("fabnotes.art", (3080, 1110, 2080, 2250)),
            ("fab.art", (4700, 1490, 1690, 2360)),
        ]:
            strokes(record(name, z.read(name)), region, w / (name + ".proof.png"))
        logs = {
            name: record(name, z.read(name))
            for name in [
                "nc_tools_auto.txt",
                "nctape.log",
                "ncroute.log",
                "ncroutebits_auto.txt",
                "nccustomization.log",
                "nclegend.log",
                "ncslot_1-10.tap",
            ]
        }
        assert (
            "'ncdrill-1-10.tap' created for holes connecting TOP and BOTTOM"
            in logs["nctape.log"]
        )
        assert re.search(r"OVAL\s+slots routed: 25", logs["ncroute.log"])
        for n in sorted(z.namelist()):
            if not n.startswith("ncdrill-"):
                continue
            data = record(n, z.read(n))
            assert "METRIC,TZ" in data and "G90" in data
            counts[n] = {}
            for tool, body in re.findall(r"^(T\d+)\n((?:[XY][^\n]+\n)+)", data, re.M):
                xy = {}
                hits = []
                for row in body.splitlines():
                    assert re.fullmatch(r"(?:[XY]-?\d+)+", row)
                    xy.update(
                        {
                            k: int(v) / 10000
                            for k, v in re.findall(r"([XY])(-?\d+)", row)
                        }
                    )
                    p = xy["X"], xy["Y"]
                    if p in stations:
                        hits.append(p)
                if hits:
                    counts[n][tool] = hits
                if tool in ["T10", "T22"]:
                    assert set(hits) == stations and len(hits) == 4
            assert bool(counts[n]) == (n == "ncdrill-1-10.tap")
        assert set(counts["ncdrill-1-10.tap"]) == {"T10", "T22"}
    with zipfile.ZipFile(next(c.glob("*ODB*zip"))) as z:
        with tarfile.open(
            fileobj=io.BytesIO(
                z.read(next(n for n in z.namelist() if n.endswith(".tgz")))
            )
        ) as t:

            def read(suffix):
                (m,) = [m for m in t.getmembers() if m.name.endswith("/" + suffix)]
                return record(m.name, t.extractfile(m).read())

            matrix = read("matrix/matrix")

            def fields(body):
                return dict(re.findall(r"^\s*(\w+)=(.*)$", body, re.M))

            layers = [
                fields(s)
                for s in re.findall(r"LAYER \{([^}]+)\}", matrix)
                if "TYPE=DRILL" in s
            ]
            (root,) = [v for v in layers if v["NAME"] == "DRILL"]
            assert root["START_NAME"] == root["END_NAME"] == ""
            attr = read("drill/attrlist")
            assert (
                ".drill_layer_direction = top2bottom" in attr and ".depth = 0" in attr
            )
            tools = [
                fields(s) for s in re.findall(r"TOOLS \{([^}]+)\}", read("drill/tools"))
            ]
            raw = read("drill/features")
            op = {}
            for dia, tol, kind in [
                ("2750", "50", "PLATED"),
                ("6000", "80", "NON_PLATED"),
            ]:
                (a,) = [v for v in tools if v["FINISH_SIZE"] == dia]
                assert (
                    a["DRILL_SIZE"],
                    a["MIN_TOL"],
                    a["MAX_TOL"],
                    a["TYPE"],
                    a["TYPE2"],
                ) == (dia, tol, tol, kind, "STANDARD")
                symbol = re.search(r"^\$(\d+) r" + dia + "$", raw, re.M)[1]
                hits = [
                    row.split()
                    for row in raw.splitlines()
                    if row.startswith("P ") and row.split()[3] == symbol
                ]
                assert len(hits) == 4 and all(h[5] == a["NUM"] for h in hits)
                assert {tuple(map(float, h[1:3])) for h in hits} == stations
                op[dia] = a
            components = read("comp_+_top/components")
            groups = {
                row.split()[6]: row
                for row in re.findall(r"^CMP .*?(?=^#|\Z)", components, re.M | re.S)
            }
            multi = groups["MEC25"]
            assert (
                "&6 no-pop2" in components
                and "1=6;" in multi
                and "P3737_A02_MOUNTING_HOLES" in multi
            )
            unlabelled = [
                tuple(map(float, r.split()[2:4]))
                for r in multi.splitlines()
                if " un_" in r
            ]
            assert set(unlabelled) == stations
            for ref, p in axes.items():
                assert (
                    "M2,155-1132-000" in groups[ref]
                    and tuple(map(float, groups[ref].split()[2:4])) == p
                )
    report = dict(
        sha256=files,
        active_hits=counts,
        drill_layers=layers,
        tool_records=op,
        unlabelled_MEC25=unlabelled,
        interpretation="Top-to-bottom chart lists both finished sizes. No unique retained operation, depth, plating or as-built variant established.",
    )
    (o / "mounting.json").write_text(json.dumps(report, indent=1))
    print(len(counts), len(layers), op)


if __name__ == "__main__":
    run()
