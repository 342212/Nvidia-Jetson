"""Static, non-interactive inspection. No script or embedded viewer execution."""

import csv, hashlib, json, os, re, zipfile
from pathlib import Path
from collections import Counter
import fitz
import numpy as np


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(identity, units, height, raw, digest):
    if identity != "2034560003" or units != ["MILLIMETRE"] or height != "5.50mm":
        raise ValueError("Wrong carrier identifier, unit or height class")
    if not (
        raw.startswith(b"ISO-10303-21;")
        and b"AP242_" in raw
        and b"MANIFOLD_SOLID_BREP(" in raw
        and raw.rstrip().endswith(b"END-ISO-10303-21;")
    ):
        raise ValueError("Not the required AP242 solid exchange representation")
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Stale evidence")


def pdf(p):
    with fitz.open(p) as d:
        hits = {}
        for n in range(1, d.xref_length()):
            obj = d.xref_object(n)
            tags = re.findall(
                r"/(?:3D\w*|U3D|PRC|EmbeddedFile\w*|RichMedia\w*|JavaScript)\b", obj
            )
            b = d.xref_stream(n) or b""
            if b"ISO-10303-21;" in b:
                tags.append("STEP")
            if b.startswith((b"PRC", b"U3D\x00")):
                tags.append("3D magic")
            if tags:
                hits[n] = tags
        return dict(
            metadata=d.metadata,
            objects=d.xref_length() - 1,
            attachments=d.embfile_names(),
            hits=hits,
            pages=[
                dict(
                    vector_paths=len(g.get_drawings()),
                    images=len(g.get_images()),
                    annots=g.annot_xrefs(),
                )
                for g in d
            ],
        )


def run():
    w, o, i, b = map(lambda k: Path(os.environ[k]), ("W", "O", "I", "B"))
    c = b / "Controlled inputs"
    files = [
        *i.iterdir(),
        *c.glob("*_sd.pdf"),
        *c.glob("*.stp"),
        c / "reference.csv",
        *c.glob("base/*.FCStd"),
        b / "evidence/kicad.json",
        *c.glob("model/mechanical/connector/geometry/*.csv"),
        *c.glob("P3737*zip"),
    ]
    index = {
        p.name: dict(
            sha256=sha(p),
            size=p.stat().st_size,
            origin="submitted or extracted" if p.parent == i else "B1 retained",
        )
        for p in files
    }
    for p in files:
        if p.suffix == ".pdf":
            index[p.name].update(pdf(p))
    zip_path = next(i.glob("*.zip"))
    with zipfile.ZipFile(zip_path) as z:
        assert not z.testzip() and len(z.infolist()) == 2
        for n in z.namelist():
            assert z.read(n) == (i / Path(n).name).read_bytes()
        index[zip_path.name]["members"] = z.namelist()
    meta = {
        k: v
        for k, v, *rest in csv.reader(
            (i / "2034560003.txt").read_text(encoding="utf-8-sig").splitlines(),
            delimiter=";",
        )
    }
    assert meta["SUPPLIER"] == "Molex"
    n, k = [json.loads((o / (p + ".json")).read_text()) for p in ("native", "kernel")]
    check(
        meta["REFERENCE"],
        k["units"],
        re.search(r"[\d.]+mm Connector", meta["DESIGN"])[0].split()[0],
        (i / "2034560003.stp").read_bytes(),
        "af99d9fe2f479d0eedb352983c0de541384bd5212342aad2131bfb2dcc82b2bd",
    )
    assert (
        k["valid"]
        and n["valid"]
        and not n["invalid_faces"]
        and n["closed"] == k["closed"] == [True]
    )
    assert (
        k["solids"] == n["topology"]["Solids"] == k["shells"] == 1
        and k["faces"] == n["topology"]["Faces"]
    )
    assert (
        np.allclose(n["bounds"], k["bounds"], atol=1e-7, rtol=0)
        and abs(n["volume"] - k["volume"]) < 1e-6
    )
    faces = json.loads((w / "faces.json").read_text())
    a = np.array([[*f["c"], f["r"]] for f in faces if f["kind"] == "Sphere"])
    other = json.loads((w / "kernelspheres.json").read_text())
    np.testing.assert_allclose(sorted(a.tolist()), sorted(other), rtol=0, atol=1e-7)
    centers, count = np.unique(a.round(5), axis=0, return_counts=True)
    assert len(count) == 314 and set(count) == {2} and np.allclose(a[:, 3], 0.30)

    def bends(r):
        return [
            f
            for f in faces
            if f["kind"] == "Cylinder"
            and abs(f["r"] - r) < 1e-6
            and abs(f["axis"][1]) > 0.99999
        ]

    lower, upper = bends(1), bends(1.1)

    def key(f):
        return (round(f["c"][0], 4), round(sum(f["b"][1::3]) / 2, 4))

    assert (
        len(lower)
        == len(upper)
        == len(set(map(key, lower)) & set(map(key, upper)))
        == 699
    )
    assert all(abs(f["b"][4] - f["b"][1] - 0.44) < 1e-6 for f in lower + upper)
    walls = [
        f
        for f in faces
        if "normal" in f
        and abs(f["normal"][0]) > 0.99
        and abs(f["b"][4] - f["b"][1] - 0.3) < 1e-5
        and f["b"][5] - f["b"][2] > 4.5
    ]
    assert len(walls) == 4
    notch = np.mean([f["b"] for f in walls], axis=0).reshape(2, 3).mean(0)
    data = dict(
        files=index,
        traceparts=meta,
        notch_midpoint_xy=notch[:2].tolist(),
        wall_faces=[f["index"] for f in walls],
        ball_count=len(count),
        ball_row_counts=sorted(Counter(centers[:, 0]).values()),
        bend_pairs=len(lower),
        guides=[f["b"] for f in faces if f["kind"] == "Cone"],
    )
    (o / "inventory.json").write_text(json.dumps(data, indent=1))
    for name, v in index.items():
        if "hits" in v:
            print(
                name,
                len(v["pages"]),
                len(v["attachments"]),
                len(v["hits"]),
                sum(p["vector_paths"] for p in v["pages"]),
                sum(p["images"] for p in v["pages"]),
            )
    print(notch)


if __name__ == "__main__":
    run()
