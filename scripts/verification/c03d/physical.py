"""C03-D. Read P3737 directly before looking at any generated site ledger."""

import csv, hashlib, io, itertools, json, math, re, tarfile, zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ROWS = "ABCDEFGHJKL"
NAME = "ORION-Footprint-Inspection"
MOD = "Molex_203456-0003_699P_PREVIEW"
MARK = "A3 A4 A63 C1 C23 C65 G60 J1 J65 L3 L4 L63".split()
IDS = {f"{r}{c}" for r in ROWS for c in range(1, 66) if r not in "ABKL" or 3 <= c <= 63}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(p):
    return json.loads(p.read_text())


def rows(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def write(p, fields, data):
    with p.open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(data)


def nm(s):
    n = Decimal(s) * 1000000
    check(n == int(n), "fractional nm")
    return int(n)


def xy(v):
    return tuple(map(nm, v[:2]))


def insert(d, k, v):
    check(k not in d, "duplicate record")
    d[k] = v


def reference(uploads):
    docs = {}
    for name, entry in load(ROOT / "validation/C03A2_sources.json").items():
        (path,) = [
            p for p in uploads.glob("*/" + name) if digest(p) == entry["sha256"]
        ][:1]
        docs[name] = path
    with zipfile.ZipFile(docs["P3737_A05_Allegro_layout_ascii_extract.zip"]) as z:
        (alg,) = z.namelist()
        layers = {s: {} for s in ["TOP", "PASTEMASK_TOP", "SOLDERMASK_TOP"]}
        functions = {}
        openings = {}
        placements = []
        with z.open(alg) as f:
            for s in f:
                if b"!J3!" not in s:
                    continue
                r = s.decode("latin1").split("!")
                if r[1] == "PACKAGE" and r[3] == "J3":
                    check(r[4] == "NO" and nm(r[5]) == 0, "Allegro placement")
                    placements.append(xy(r[6:]))
                elif r[4:6] == ["J3", "PIN"] and r[6] in layers:
                    check(
                        r[8] == "CIRCLE"
                        and r[12] == r[13]
                        and xy(r[10:]) == xy(r[30:]),
                        "Allegro geometry",
                    )
                    insert(layers[r[6]], r[20], (*xy(r[10:]), nm(r[12])))
                    if r[6] == "TOP":
                        functions[r[20]] = r[21]
                elif r[4:7] == ["J3", "PACKAGE GEOMETRY", "NV_SOLDERMASK_TOP"]:
                    check(
                        r[8] == "ARC"
                        and r[10:12] == r[12:14]
                        and math.dist(xy(r[10:]), xy(r[14:])) == nm(r[16]),
                        "mask arc",
                    )
                    insert(openings, xy(r[14:]), 2 * nm(r[16]))
    (pivot,) = placements
    top = layers["TOP"]
    check(
        all(set(l) == IDS for l in layers.values()) and len(openings) == 699,
        "Allegro inventory",
    )
    # Separate upstream export, same design. Use component, toeprint and package.
    with zipfile.ZipFile(docs["P3737_A05_ValorODB_database.zip"]) as z:
        (tgz,) = [n for n in z.namelist() if n.endswith(".tgz")]
        with tarfile.open(fileobj=io.BytesIO(z.read(tgz)), mode="r:gz") as t:

            def data(name):
                (f,) = [m for m in t if m.name.endswith("/steps/cad/" + name)]
                text = t.extractfile(f).read().decode("latin1")
                check("UNITS=MM" in text, "ODB units")
                return text

            (component,) = [
                part
                for part in re.split(
                    "^CMP ", data("layers/comp_+_top/components"), flags=re.M
                )[1:]
                if part.split("\n", 1)[0].split()[5] == "J3"
            ]
            header = component.splitlines()[0].split()
            check(
                xy(header[1:]) == pivot and header[3:5] == ["0.0", "N"], "ODB placement"
            )
            package = re.split("^PKG ", data("eda/data"), flags=re.M)[
                1 + int(header[0])
            ]
            local = {}
            toes = {}
            for line in component.splitlines():
                a = line.split()
                if line.startswith("TOP "):
                    insert(toes, a[8], xy(a[2:]))
            for line in package.splitlines():
                a = line.split()
                if line.startswith("PIN "):
                    insert(local, a[1], xy(a[3:]))
            check(
                toes == {i: p[:2] for i, p in top.items()} and set(local) == IDS,
                "ODB toeprints",
            )
            for layer in ("spt", "top", "smt"):
                text = data("layers/" + layer + "/features")
                if layer == "smt":
                    masks = Counter()
                    for a, b, x, y in re.findall(
                        r"^S P [^\n]*\nOB ([-.\d]+) ([-.\d]+) I\nOC \1 \2 ([-.\d]+) ([-.\d]+) [YN]\nOE\nSE",
                        text,
                        re.M,
                    ):
                        pt = (Decimal(x) * 1000000, Decimal(y) * 1000000)
                        if pt in openings:
                            check(Decimal(y) == Decimal(b), "ODB circle")
                            masks[pt, 2 * abs(nm(a) - nm(x))] += 1
                    check(masks == Counter(openings.items()), "ODB mask")
                else:
                    apertures = {
                        int(i) for i in re.findall(r"^\$(\d+) r500$", text, re.M)
                    }
                    flashes = Counter(
                        (Decimal(x) * 1000000, Decimal(y) * 1000000)
                        for x, y, d in re.findall(
                            r"^P ([-.\d]+) ([-.\d]+) (\d+) P ", text, re.M
                        )
                        if int(d) in apertures
                    )
                    check(
                        all(flashes[p] == 1 for p in toes.values()),
                        "ODB flash " + layer,
                    )
    ref = {}
    for k, (x, y, cu) in top.items():
        check(local[k] == (x - pivot[0], y - pivot[1]), "ODB local")
        check(
            layers["PASTEMASK_TOP"][k] == (x, y, 500000)
            and cu == 500000
            and layers["SOLDERMASK_TOP"][k] == (x, y, 600000),
            "Allegro stack",
        )
        # DG Fig 3-2 carrier front. Board-up Y becomes down on the KiCad canvas.
        ref[k] = (local[k][0], -local[k][1], cu, openings[x, y], 500000)
    check(Counter(openings.values()) == {550000: 243, 600000: 456}, "mask groups")
    return ref, pivot, functions


def parse(s):
    # Small independent reader for these native files. Preserve repeated keys.
    stack = [[]]
    for token in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^()\s"]+', s):
        if token == "(":
            stack.append([])
        elif token == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    (root,) = stack[0]
    check(len(stack) == 1, "unbalanced")
    return root


def many(t, name):
    return [x for x in t if isinstance(x, list) and x[0] == name]


def one(t, name):
    m = many(t, name)
    check(len(m) == 1, "field " + name)
    return m[0][1:]


def footprint(tree, board=False):
    if board:
        check(
            tree[0] == "kicad_pcb"
            and all(
                x[0]
                in "version generator generator_version general paper layers setup footprint embedded_fonts net".split()
                for x in tree[1:]
            ),
            "board features",
        )
        check(all(n[1:] == ["0", ""] for n in many(tree, "net")), "named net")
        tree = one(tree, "footprint")
        check(tree[0] == "ORION_PRIVATE_FOOTPRINT:" + MOD, "library link")
        at = one(tree, "at")
        check(
            xy(at) == (100000000, 75000000) and (len(at) == 2 or Decimal(at[2]) == 0),
            "instance",
        )
    else:
        check(tree[:2] == ["footprint", MOD] and not many(tree, "at"), "library")
    check(
        one(tree, "layer") == ["F.Cu"]
        and set(one(tree, "attr"))
        == set("smd board_only dnp exclude_from_pos_files exclude_from_bom".split()),
        "side or use",
    )
    check(
        all(
            t[0]
            in "property at uuid version generator generator_version layer descr tags attr embedded_fonts duplicate_pad_numbers_are_jumpers fp_text fp_line pad".split()
            for t in tree
            if isinstance(t, list)
        ),
        "footprint features",
    )
    graphics = many(tree, "fp_line") + many(tree, "fp_text")
    check(
        len(graphics) == 18 and all(one(t, "layer") == ["Dwgs.User"] for t in graphics),
        "graphics",
    )
    check(
        all(
            one(p, "layer")[0] in ["Dwgs.User", "F.Fab"] for p in many(tree, "property")
        ),
        "property layers",
    )
    sites = {}
    for p in many(tree, "pad"):
        pos = one(p, "at")
        check(
            p[2:4] == ["smd", "circle"] and (len(pos) == 2 or Decimal(pos[2]) == 0),
            "pad tech",
        )
        check(sorted(one(p, "layers")) == ["F.Cu", "F.Mask", "F.Paste"], "pad layers")
        check(
            sorted(x[0] for x in p[4:])
            == sorted(
                "at size layers uuid solder_mask_margin solder_paste_margin solder_paste_margin_ratio".split()
            ),
            "pad fields",
        )
        w, h = map(nm, one(p, "size"))
        check(
            w == h
            and all(
                one(p, n) == ["0"]
                for n in ["solder_paste_margin", "solder_paste_margin_ratio"]
            ),
            "paste or shape",
        )
        insert(
            sites, p[1], (*xy(pos), w, w + 2 * nm(one(p, "solder_mask_margin")[0]), w)
        )
    check(set(sites) == IDS, "IDs")
    return sites


def read_native(project):
    mod = project / (NAME + ".pretty") / (MOD + ".kicad_mod")
    return parse(mod.read_text()), parse((project / (NAME + ".kicad_pcb")).read_text())


def verify(sites, ref):
    check(set(sites) == set(ref), "site IDs")
    for k, p in sites.items():
        check(p[:2] == ref[k][:2], "location")
        check(p[2:] == ref[k][2:], "aperture")


def orientation(sites, ref):
    counts = {}
    for swap, sx, sy in itertools.product((0, 1), (1, -1), (1, -1)):
        matches = {
            k
            for k, (x, y, *_) in ref.items()
            if (sx * (y if swap else x), sy * (x if swap else y)) == sites[k][:2]
        }
        counts[f"{sx:+d}{'y' if swap else 'x'},{sy:+d}{'x' if swap else 'y'}"] = [
            len(matches),
            len(matches.intersection(MARK)),
        ]
    check(
        sum(t == [699, 12] for t in counts.values()) == 1
        and counts["+1x,+1y"] == [699, 12],
        "orientation",
    )
    return counts


def geometry(out, sites, ref):
    keys = sorted(sites, key=lambda k: (ROWS.index(k[0]), int(k[1:])))
    phases = {}
    ys = []
    for r in ROWS:
        line = [sites[k] for k in keys if k.startswith(r)]
        (y,) = {t[1] for t in line}
        ys.append(y)
        phases[r] = [
            int(a[1:])
            for a, b in itertools.pairwise([k for k in keys if k.startswith(r)])
            if sites[b][0] - sites[a][0] == 1300000
        ]
        check(
            all(b[0] - a[0] in (900000, 1300000) for a, b in itertools.pairwise(line)),
            "pitch",
        )
    check(all(a - b == 1500000 for a, b in itertools.pairwise(ys)), "row step")
    bounds = [[min(axis), max(axis)] for axis in list(zip(*sites.values()))[:2]]
    residuals = [(k, sites[k][0] - ref[k][0], sites[k][1] - ref[k][1]) for k in keys]
    write(out / "residuals.csv", "id dx_nm dy_nm", residuals)
    metrics = {}
    for dim, values in zip(
        ("x", "y", "radial"),
        (
            [abs(dx) for k, dx, dy in residuals],
            [abs(dy) for k, dx, dy in residuals],
            [math.hypot(dx, dy) for k, dx, dy in residuals],
        ),
    ):
        metrics[dim] = dict(
            max_nm=max(values),
            mean_absolute_nm=sum(values) / 699,
            rms_nm=math.sqrt(sum(v * v for v in values) / 699),
        )
    neighbors = defaultdict(list)
    best = [math.inf] * 4
    ties = [[] for _ in best]
    with (out / "pairs.csv").open("x") as f:
        f.write("a,b,squared_distance_nm2,center_nm,copper_nm,mask_nm,paste_nm\n")
        for count, (a, b) in enumerate(itertools.combinations(keys, 2), 1):
            u, v = sites[a], sites[b]
            sq = (u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2
            dist = math.sqrt(sq)
            ds = [dist] + [dist - (u[j] + v[j]) / 2 for j in (2, 3, 4)]
            for k, m in [(a, b), (b, a)]:
                if not neighbors[k] or neighbors[k][0][0] > sq:
                    neighbors[k] = [(sq, m)]
                elif neighbors[k][0][0] == sq:
                    neighbors[k].append((sq, m))
            for j, n in enumerate(ds):
                if n < best[j]:
                    best[j], ties[j] = n, []
                if n == best[j]:
                    ties[j].append((a, b))
            f.write(f"{a},{b},{sq}," + ",".join(map(str, ds)) + "\n")
    check(count == 243951 and best == [900000, 400000, 300000, 400000], "pair minima")
    names = "center copper mask paste".split()
    write(
        out / "minimum_pairs.csv",
        "measure a b nm",
        ((names[j], a, b, int(best[j])) for j in range(4) for a, b in ties[j]),
    )
    write(
        out / "nearest.csv",
        "id nearest squared_nm2",
        ((k, m, sq) for k in keys for sq, m in neighbors[k]),
    )
    return dict(
        pairs=count,
        minimum_nm=dict(zip(names, best)),
        tie_counts=dict(zip(names, map(len, ties))),
        bounds_nm=bounds,
        midpoint_nm=[sum(axis) // 2 for axis in bounds],
        row_pitch_nm=ys[0] - ys[1],
        stagger_at_column_3_nm=[
            sites[b + "3"][0] - sites[a + "3"][0] for a, b in itertools.pairwise(ROWS)
        ],
        long_pitch_after_column=phases,
        residuals=metrics,
    )


def without_uuid(t):
    if not isinstance(t, list):
        return t
    return [without_uuid(x) for x in t if not isinstance(x, list) or x[0] != "uuid"]


def db(work, relative, table):
    import sqlite3

    f = work / "sv" / relative
    check(
        digest(f)
        == load(work / "c02b-manifest-Frozen/manifest.json")["hashes"][relative],
        "database",
    )
    con = sqlite3.connect(f.as_uri() + "?mode=ro&immutable=1", uri=True)
    con.row_factory = sqlite3.Row
    result = [dict(r) for r in con.execute('select * from "' + table + '"')]
    con.close()
    return result


def symbol(work):
    (f,) = (work / "c02b-native-C02C1B").glob("*.kicad_sym")
    check(
        digest(f) == "dad1c7372ffdd9c3517a6372ae066b739e8a7b450471cd79f38be52bc9c2024b",
        "symbol",
    )
    sig = {}
    for unit in many(one(parse(f.read_text()), "symbol"), "symbol"):
        for pin in many(unit, "pin"):
            insert(sig, one(pin, "number")[0], one(pin, "name")[0])
    check(sig.keys() == IDS, "symbol inventory")
    return sig


def audit(work, out):
    check(not out.resolve().is_relative_to(ROOT), "private only")
    ref, pivot, signals = reference(work / "attachments")
    check(pivot == (39500000, 71565000), "pivot")
    project = out / "original" / NAME
    a, b = read_native(project)
    lib = footprint(a)
    board = footprint(b, True)
    for model in (lib, board):
        verify(model, ref)
    scores = orientation(lib, ref)
    check(orientation(board, ref) == scores, "mounted")
    sem = hashlib.sha256(
        json.dumps(without_uuid([a, ["footprint", *one(b, "footprint")]])).encode()
    ).hexdigest()
    check(
        sem
        == load(ROOT / "validation/C03C_geometry_summary.json")["readback"][
            "native_semantic_hash"
        ],
        "semantic digest",
    )
    pins = symbol(work)
    registry = db(
        work,
        "current/hardware/pinmux/connector/orion_connector.sqlite",
        "contact_registry",
    )
    reserved = {
        row["connector_position"]
        for row in registry
        if row["reserved_status"] == "RESERVED"
    }
    check(len(reserved) == 38 and reserved <= pins.keys(), "commercial")
    geom = work / "c03b/delivery/mechanical/connector/geometry"
    manifest = geom / "geometry_manifest.json"
    check(
        digest(manifest)
        == load(ROOT / "validation/C03B_geometry_summary.json")["sha256"][
            manifest.name
        ],
        "C03-B",
    )
    for n, h in load(manifest)["files_sha256"].items():
        check(digest(geom / n) == h, "C03-B " + n)
    ledger = {}
    for r in rows(geom / "pad_geometry.csv"):
        k = r["pad_number"]
        check(
            k == r["nvidia_contact_id"]
            and r["manufacturer_contact_id"] == ROWS[::-1][ROWS.index(k[0])] + k[1:],
            "mapping",
        )
        check(
            (k in reserved) == (r["electrical_restriction"] == "RESERVED_HOLD"),
            "reserved site",
        )
        insert(
            ledger,
            k,
            tuple(
                int(r[f])
                for f in "x_local_nm y_local_nm copper_diameter_nm mask_opening_nm paste_opening_nm".split()
            ),
        )
    verify(ledger, ref)
    landmarks = rows(geom / "orientation_landmarks.csv")
    check({r["nvidia_id"] for r in landmarks} == set(MARK), "landmarks")
    for r in landmarks:
        k = r["nvidia_id"]
        check((int(r["local_x_nm"]), int(r["local_y_nm"])) == ref[k][:2], "mark")
        check(re.sub(r"_\d+$", "", signals[k]) == pins[k], "landmark name " + k)
    check(len(set(ref.values())) == 699, "distinct")
    dest = out / "physical"
    dest.mkdir()
    write(
        dest / "reference.csv",
        "id x_nm y_nm copper_nm mask_nm paste_nm allegro symbol reserved",
        (
            (k, *p, signals[k], pins[k], int(k in reserved))
            for k, p in sorted(ref.items())
        ),
    )
    result = geometry(dest, lib, ref)
    check(result["midpoint_nm"] == [0, 200000], "recentered")
    stagger = Counter(
        lib[b + str(c)][0] - lib[a + str(c)][0]
        for a, b in itertools.pairwise(ROWS)
        for c in range(1, 66)
        if a + str(c) in lib and b + str(c) in lib
    )
    check(stagger == {200000: 317, -200000: 317}, "stagger")
    result["column_stagger_nm"] = dict(stagger)
    result["orientation_axes"] = ["individual sites", "landmarks"]
    result.update(
        semantic_sha256=sem,
        placement_nm=pivot,
        orientations_sites_and_landmarks=scores,
        contacts=len(lib),
        symbol=len(pins),
        reserved=len(reserved),
        voids=715 - len(lib),
        mask_nm=Counter(p[3] for p in ref.values()),
    )
    (dest / "geometry.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["tie_counts"], result["residuals"])


if __name__ == "__main__":
    import sys

    audit(*[Path(p).resolve() for p in sys.argv[1:]])
