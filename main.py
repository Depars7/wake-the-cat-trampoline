#!/usr/bin/env python3
"""Wake the Cat entry: emit the committed 1024x1024 PNG to /output/entry.png.

The artwork (a frantic little alarm clock bouncing off a blissfully asleep
orange cat's belly like a trampoline) was generated at build time and is
committed next to this script as entry.png. This program only validates the
asset and copies it to the output directory, using nothing but the standard
library, so it runs unchanged in the offline grader sandbox.
"""

import hashlib
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576


def fail(message):
    print(f"wake-the-cat: error: {message}", file=sys.stderr)
    raise SystemExit(1)


def validate_png(path):
    """Check the PNG signature, dimensions and size cap of the asset."""
    try:
        with open(path, "rb") as handle:
            header = handle.read(24)
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
    except OSError as exc:
        fail(f"cannot read asset {path}: {exc}")
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        fail("asset is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"asset is {width}x{height}, expected 1024x1024")
    if size > MAX_BYTES:
        fail(f"asset is {size} bytes, over the 1 MiB cap")
    return size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    asset = os.path.join(here, "entry.png")
    size = validate_png(asset)

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output directory {output_dir}: {exc}")

    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(asset, destination)
    try:
        os.chmod(destination, 0o644)
    except OSError:
        pass  # the copy already landed; permissions are best-effort only

    # Prove the emitted file is byte-identical to the committed asset, so a
    # truncated copy can never silently reach the judge.
    def digest(path):
        hasher = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    asset_digest = digest(asset)
    if digest(destination) != asset_digest:
        fail("output copy differs from the committed asset")
    print(f"wrote {destination} ({size} bytes, 1024x1024, sha256 {asset_digest[:16]})")


if __name__ == "__main__":
    main()
