"""Create an ordered, self-verifying C04-A delivery outside the repository."""

import hashlib
from pathlib import Path
import sys
import zipfile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package(src, archive, target):
    repo = Path(__file__).resolve().parents[2]
    if any(p.is_relative_to(repo) for p in (src, archive, target)):
        raise ValueError("external paths required")
    if (
        target.exists()
        or archive.exists()
        or archive.is_relative_to(src)
        or target.is_relative_to(src)
    ):
        raise ValueError("use separate new destinations")
    members = sorted(src.iterdir())
    if any(
        not p.is_file()
        or p.is_symlink()
        or p.suffix
        not in (
            ".json",
            ".png",
            ".glb",
            ".html",
            ".FCStd",
            ".md",
            ".txt",
            ".svg",
            ".pdf",
            ".csv",
        )
        for p in members
    ):
        raise ValueError("unexpected source files")
    manifest = src / "SHA256SUMS"
    with manifest.open("x") as f:
        for path in members:
            f.write(sha(path) + "  " + path.name + "\n")
    with zipfile.ZipFile(archive, "x") as z:
        for p in members + [manifest]:
            z.writestr(
                zipfile.ZipInfo(p.name, (2026, 1, 1, 0, 0, 0)),
                p.read_bytes(),
                compress_type=zipfile.ZIP_DEFLATED,
            )
    target.mkdir()
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError("CRC")
        for item in z.infolist():
            if Path(item.filename).name != item.filename:
                raise ValueError("non-flat member")
            with (target / item.filename).open("xb") as f:
                f.write(z.read(item))
    if sha(manifest) != sha(target / manifest.name):
        raise ValueError("manifest changed")
    for p in members:
        if sha(p) != sha(target / p.name):
            raise ValueError(p.name)
    print(len(members), "payloads verified", sha(archive))


if __name__ == "__main__":
    package(*(Path(s).resolve() for s in sys.argv[1:]))
