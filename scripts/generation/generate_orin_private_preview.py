"""Generate a private inspection project only from the exact C02-B.1 manifest."""
import argparse
import os
from pathlib import Path
import sys
from uuid import uuid5, NAMESPACE_URL

from generate_restricted_preview import box, field, font, mm, text, FLAGS
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"verification"))
import orin_preview_profile as profile
from verify_orin_preview_manifest import guard, load, private, require


def uid(key):
    return str(uuid5(NAMESPACE_URL, "urn:orion:c02b:" + str(key)))


def badge(pin):
    if not pin["hold"]:
        return profile.TAGS[pin["type"]], None
    marker = profile.HOLDS[pin["hold"]]
    if pin["disposition"] == "BLOCKED":
        return marker, "block"
    if pin["quarantine"]:
        return marker, "quarantine"
    return marker, "open" if pin["type"] == "no_connect" else "review"


def inputs(manifest):
    guard()
    units = load(manifest)["units"]
    require(sorted(n for _,row in profile.ROWS for n in row) == list(range(1,31)), "Layout ownership")
    for unit in units:
        for pin in unit["pins"]:
            label, style = badge(pin)
            require(bool(style) == bool(pin["hold"]) and len(label) <= 10, "Missing warning")
    return units


def write_files(raw, files):
    require(set(files) == set(profile.NATIVE), "Unexpected file inventory")
    directory = private(raw, "native", new=True)
    handle = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name, data in files.items():
            fd = os.open(name, os.O_WRONLY | os.O_EXCL | os.O_CREAT | os.O_NOFOLLOW, 0o600, dir_fd=handle)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(data)
    finally:
        os.close(handle)
