"""Package only approved private C03-C files into a new external directory."""

import argparse, hashlib, shutil, zipfile
from pathlib import Path
from connector_geometry import ROOT, need, read, sha

N = "ORION-Footprint-Inspection"
MOD = "Molex_203456-0003_699P_PREVIEW.kicad_mod"


def package(project, dest):
    base = project.resolve()
    out = dest.resolve()
    for p in (base, out):
        need(
            not p.is_relative_to(ROOT)
            and not any(
                ((q / ".git").is_file() or (q / ".git/HEAD").exists())
                for q in [p, *p.parents]
            ),
            "private folders only",
        )
    need(not out.is_relative_to(base), "separate destination")
    drawings = [f"drawings/{N}.pdf"] + [
        f"drawings/{ext}/{n:02}.{ext}" for ext in ("png", "svg") for n in range(1, 11)
    ]
    evidence = [
        "evidence/" + s
        for s in "native.pdf trial.json drc.json run2.json final.json".split()
    ]
    evidence += [
        f"evidence/{N}-{layer}.svg"
        for layer in "F_Cu F_Mask F_Paste User_Drawings".split()
    ]
    evidence += [
        f"evidence/gui/{n}.png"
        for n in "board embedded library origin pad paste override".split()
    ]
    evidence += [
        "validation/" + file
        for file in (
            "readback.csv readback.json native_flashes.csv native_plots.json web_polygons.json margin_tests.json "
            "C03C_drc_summary.json C03C_mutation_results.csv C03C_native_comparison.csv "
            "C03-C_MARGIN_INHERITANCE.md C03-C_NATIVE_READBACK.md C03-C_MASK_AND_PASTE_VALIDATION.md C03C_remaining_blockers.csv"
        ).split()
    ]
    mod = N + ".pretty/" + MOD
    core = [mod, N + ".kicad_pro", N + ".kicad_pcb", "fp-lib-table"]
    files = {n: base / n for n in drawings + evidence + core}
    files["README.md"] = ROOT / "documentation/C03-C_WINDOWS.md"
    for key, f in files.items():
        need(f.is_file() and f.resolve() == f and f.stat().st_size > 0, key)
        if f.suffix not in (".png", ".pdf"):
            need(
                not any(
                    prefix in f.read_text()
                    for prefix in ["/workspace/", "/tmp/", "/home/", "file:///"]
                ),
                key,
            )
    for n, h in read(base / "validation/native_plots.json")["source_sha256"].items():
        need(sha(files[n]) == h, n)
    out.mkdir(parents=True)

    def archive(name, entries):
        with zipfile.ZipFile(out / name, "x", zipfile.ZIP_DEFLATED) as z:
            sums = []
            for n in sorted(entries):
                content = files[n].read_bytes()
                z.writestr(N + "/" + n, content)
                sums.append(hashlib.sha256(content).hexdigest() + "  " + n + "\n")
            z.writestr(N + "/SHA256SUMS", "".join(sums))
        with zipfile.ZipFile(out / name) as z:
            need(z.testzip() is None, name)

    archive(N + ".zip", files)
    archive("ORION-Footprint-Drawings.zip", drawings)
    archive("ORION-Footprint-Evidence.zip", evidence)
    for n, name in [
        (mod, MOD),
        (drawings[0], N + ".pdf"),
        ("drawings/png/01.png", "ORION-Footprint-Overview.png"),
    ]:
        shutil.copyfile(files[n], out / name)
    sums = [f"{sha(f)}  {f.name}\n" for f in sorted(out.iterdir())]
    (out / "SHA256SUMS").write_text("".join(sums))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    package(args.project, args.destination)
