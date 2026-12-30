"""Build the standalone glTF and inline its binary and Three.js into an offline viewer."""

import base64, hashlib, json, struct, sys
from pathlib import Path
import numpy as np

P = "ORION-X64-C04A-"
PALETTE = [
    "284355",
    "116853",
    "344558",
    "455368",
    "afc4d0",
    "d69255",
    "8394ae",
    "91afc8",
    "cb7945",
    "cb7945",
    "687f94",
] + ["34495f"] * 8


def packed(mesh, pads):
    doc = {
        "asset": {
            "version": "2.0",
            "generator": "ORION-X64 C04-A / FreeCAD",
            "extras": {
                "units": "m",
                "nominal_d_mm": 8,
                "status": "PROVISIONAL / NO SUPPLIER MATE",
            },
        },
        "scene": 0,
        "scenes": [{"nodes": []}],
        "materials": [],
        "accessors": [],
        "bufferViews": [],
        "meshes": [],
        "nodes": [],
    }
    data = bytearray()

    def buffer(a, pos):
        body = a.tobytes()
        rec = dict(
            bufferView=len(doc["bufferViews"]),
            componentType=5126 if pos else 5125,
            count=len(a),
            type="VEC3" if pos else "SCALAR",
        )
        if pos:
            rec.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        doc["bufferViews"].append(
            dict(
                buffer=0,
                byteOffset=len(data),
                byteLength=len(body),
                target=34962 if pos else 34963,
            )
        )
        doc["accessors"].append(rec)
        data.extend(body)
        return len(doc["accessors"]) - 1

    def add(label, points, faces, tint, alpha=1, category="module"):
        i = len(doc["nodes"])
        v = np.array(points, float)[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
        a = buffer(v.astype("<f4"), True)
        b = buffer(np.asarray(faces, dtype="<u4").ravel(), False)
        rgb = [(int(tint[t : t + 2], 16) / 255) ** 2.2 for t in (0, 2, 4)]
        doc["materials"].append(
            dict(
                name=tint,
                doubleSided=True,
                alphaMode="BLEND" if alpha < 1 else "OPAQUE",
                pbrMetallicRoughness=dict(
                    baseColorFactor=rgb + [alpha],
                    metallicFactor=0.18,
                    roughnessFactor=0.55,
                ),
            )
        )
        doc["meshes"].append(
            dict(
                name=label,
                primitives=[dict(attributes={"POSITION": a}, indices=b, material=i)],
            )
        )
        doc["nodes"].append(dict(name=label, mesh=i, extras=dict(category=category)))
        doc["scenes"][0]["nodes"].append(i)

    names = {
        1: "Module PCB",
        2: "Connector region - simplified",
        4: "TTP side",
        10: "Bottom cover",
    }
    for item in mesh:
        i = item["index"]
        add(
            names.get(i, "Solid " + str(i) if i < 19 else "Open surface " + str(i)),
            np.array(item["vertices"]) + [-1.5, 4.25, 8],
            item["faces"],
            PALETTE[i] if i < 19 else "83b6d1",
            1 if i < 19 else 0.18,
            "module" if i < 19 else "shells",
        )
    add(
        "B | datum plane only",
        [[-9, -9, 0], [88, -9, 0], [88, 101, 0], [-9, 101, 0]],
        [[0, 1, 2], [0, 2, 3]],
        "51b9b1",
        0.15,
        "plane",
    )
    vertices, indices = [], []
    for x, y in pads.values():
        n = len(vertices)
        theta = np.arange(32) * np.pi / 16
        vertices.extend(
            zip(x + 0.25 * np.cos(theta), y + 0.25 * np.sin(theta), np.zeros(32))
        )
        indices.extend([[n, n + j, n + j + 1] for j in range(1, 31)])
    add("J3 | 699 nominal disks", vertices, indices, "ee9828", 1, "pads")
    doc["buffers"] = [dict(byteLength=len(data))]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    return (
        struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(text) + len(data), len(text), b"JSON"
        )
        + text
        + struct.pack("<I4s", len(data), b"BIN\0")
        + data
    )


def main(raw, out, three):
    mesh = json.loads((raw / "mesh.json").read_text())
    pads = json.loads((raw / "pads.json").read_text())
    blob = packed(mesh, pads)
    (out / (P + "Inspection.glb")).write_bytes(blob)
    tpl = Path(__file__).with_name("viewer.html").read_text()
    lib = (three / "build/three.min.js").read_text()
    lic = (three / "LICENSE").read_text()
    html = (
        tpl.replace("__ENGINE__", "/*" + lic + "*/\n" + lib)
        .replace("__GLB__", base64.b64encode(blob).decode())
        .replace("__PADS__", json.dumps(pads))
    )
    (out / (P + "Viewer.html")).write_text(html)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
