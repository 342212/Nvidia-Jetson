"""Replace only the blank Qt offscreen thumbnail with the CAD isometric view."""

import io, sys, zipfile
from pathlib import Path
from PIL import Image


def embed(source, view, target):
    with Image.open(view) as picture:
        picture.thumbnail((256, 256))
        png = io.BytesIO()
        picture.save(png, format="PNG")
    key = "thumbnails/Thumbnail.png"
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(
        target, "x", zipfile.ZIP_DEFLATED
    ) as dst:
        for name in src.namelist():
            if name != key:
                dst.writestr(name, src.read(name))
        dst.writestr(key, png.getvalue())
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(target) as dst:
        assert dst.testzip() is None
        assert all(dst.read(n) == src.read(n) for n in src.namelist() if n != key)


if __name__ == "__main__":
    embed(*map(Path, sys.argv[1:]))
