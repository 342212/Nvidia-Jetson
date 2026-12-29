"""Verify A3 SVG and exported PDF primitives against the canonical local ledger."""

import sys, re, math
from pathlib import Path
import xml.etree.ElementTree as tree
import fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
from connector_geometry import records, inputs, need, dump, WARNING


def check(out):
    report = []
    shots = out / "inspection"
    shots.mkdir(exist_ok=True)
    rows = records(out / "mechanical/connector/geometry/pad_geometry.csv")
    sites = {p["pad_number"]: p for p in rows}
    files = sorted((out / "drawings").glob("*.svg"))
    pdf = fitz.open(out / "ORION-X64-C03-B-Geometry.pdf")
    need(len(pdf) == len(files) == 10, "sheet count")
    # Expected frames and scales specified in drawing units (four per paper mm).
    layout = [
        (24, [531]),
        (20, [435]),
        (16, [384, 713]),
        (24, [531]),
        (24, [531]),
        (24, [531]),
        (12, [381, 704]),
        (240, [337]),
        (16, [388]),
        (24, [531]),
    ]
    factor = 72 / 25.4 / 4
    for n, (svg, page, (scale, cycles)) in enumerate(zip(files, pdf, layout), 1):
        root = tree.parse(svg).getroot()
        text = " ".join(page.get_text().split())
        need(
            svg.stem.startswith(f"{n:02}-")
            and f"C03-B / {n:02} OF 10" in text
            and WARNING in text,
            "sheet order or warning",
        )
        need(
            "ABDERRAHIM AKABL" in text and not page.get_images(),
            "owner or raster image",
        )
        need(
            root.get("viewBox") == "0 0 1680 1188"
            and root.get("width") == "420mm"
            and root.get("height") == "297mm",
            "A3 SVG",
        )
        need(
            abs(page.rect.width - 1680 * factor) < 0.001
            and abs(page.rect.height - 1188 * factor) < 0.001,
            "A3 PDF",
        )
        need(
            all(page.rect.contains(fitz.Rect(w[:4])) for w in page.get_text("words")),
            "clipping",
        )
        bar = root.find(".//{*}line[@class='scale']")
        length = 1 if n == 8 else 5
        need(float(bar.get("x2")) - float(bar.get("x1")) == length * scale, "bar")
        drawings = page.get_drawings()
        need(
            any(
                abs(d["rect"].width - length * scale * factor) < 0.01
                and abs(d["rect"].y0 - 160 * factor) < 0.01
                for d in drawings
            ),
            "PDF scale",
        )
        circles = [
            d["rect"]
            for d in drawings
            if len(d["items"]) == 4 and all(item[0] == "c" for item in d["items"])
        ]
        elements = root.findall(".//{*}circle")
        need(len(circles) == len(elements), "vector circle count")
        ids = []
        maxcenter = maxdiam = 0
        for idx, (el, r) in enumerate(zip(elements, circles)):
            k = el.get("data-site")
            if not k:
                continue
            p = sites[k]
            x, y = [int(p[a + "_local_nm"]) / 1e6 for a in "xy"]
            if n == 8:
                x = 420 + (x - int(sites["B3"]["x_local_nm"]) / 1e6) * scale
                y = 337 + (y - int(sites["B3"]["y_local_nm"]) / 1e6) * scale
            else:
                x = 840 + x * scale
                y = cycles[len(ids) // 699] + y * scale
            field = {5: "mask_opening_nm", 6: "paste_opening_nm"}.get(
                n, "copper_diameter_nm"
            )
            diam = int(p[field]) / 1e6 * scale
            for prop, v in zip(["cx", "cy", "r"], [x, y, diam / 2]):
                need(el.get(prop) == f"{v:.6f}", "SVG site " + k)
            maxcenter = max(
                maxcenter,
                abs((r.x0 + r.x1) / 2 - x * factor),
                abs((r.y0 + r.y1) / 2 - y * factor),
            )
            maxdiam = max(
                maxdiam, abs(r.width - diam * factor), abs(r.height - diam * factor)
            )
            ids.append(k)
        need(
            ids == (["A3", "A4", "B3", "B4"] if n == 8 else list(sites) * len(cycles)),
            "site order",
        )
        # Cairo 1/256 pt path quantization plus PDF decimal serialization.
        # This bound checks the drawing only. CAD comparisons require exact integers.
        need(
            maxcenter < 0.005 and maxdiam < 0.010,
            f"PDF export {n} {maxcenter} {maxdiam}",
        )
        if n == 1:
            need(
                set(re.findall(r"\b[A-HJ-L]\d+\b", text)) >= sites.keys(), "identifiers"
            )
        report.append(
            dict(
                page=n,
                pads=len(ids),
                max_center_component_pt=maxcenter,
                max_diameter_component_pt=maxdiam,
            )
        )
        page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(shots / f"sheet-{n:02}.png")
    dump(shots / "drawing_checks.json", report)
    print(
        "PASS 10 SVG and vector PDF sheets", sum(p["pads"] for p in report), "instances"
    )


if __name__ == "__main__":
    check(inputs(__doc__, controlled=False).out)
