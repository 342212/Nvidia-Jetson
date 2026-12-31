import fitz, os, io, json, openpyxl, hashlib, re
from pathlib import Path

w, o, i = map(lambda k: Path(os.environ[k]), ["W", "O", "I"])
for code, path in [
    ("DG", next(i.glob("*Series_Design*pdf"))),
    ("DS", next(i.glob("*Data-Sheet*"))),
    ("A", next(i.glob("*Concept*"))),
    ("ASS", next(i.glob("*assembly*pdf"))),
]:
    d = fitz.open(path)
    if code in ("DG", "DS"):
        assert (
            path.read_bytes()
            == Path("/workspace/sv/files/" + code + ".pdf").read_bytes()
        )
    for n in d.embfile_names():
        if Path(n).name != n or not n.endswith(".nvxlsx"):
            raise ValueError("Unexpected attachment")
        b = d.embfile_get(n)
        (w / n).write_bytes(b)
        wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)
        print(n, [(s.title, s.max_row) for s in wb])
        for j, s in enumerate(wb):
            with (
                w
                / (
                    n.split("Orin_")[-1].replace("Series_", "").split("_")[0]
                    + str(j)
                    + ".tsv"
                )
            ).open("w") as f:
                for k, row in enumerate(s.values, 1):
                    print(
                        k,
                        *[
                            str(v if v is not None else "").strip().replace("\n", " ")
                            for v in row
                        ],
                        sep="\t",
                        file=f,
                    )
    print(code, len(d))
    for k, p in enumerate(d, 1):
        (w / f"{code}{k}.txt").write_text(p.get_text())
        if code in ["A", "ASS"]:
            p.get_pixmap(matrix=fitz.Matrix(0.86, 0.86)).save(w / f"{code}{k}.png")
            (w / f"{code}{k}.json").write_text(json.dumps(p.get_text("words")))
