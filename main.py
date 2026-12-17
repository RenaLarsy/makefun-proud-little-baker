#!/usr/bin/env python3
"""Proud Little Baker: write the entry picture to /output/entry.png.

The picture is an original square image created for this entry and shipped
in this repository as proud-little-baker.jpg: a tiny flour-dusted kitchen
robot, chef hat slipping, proudly presenting a comically oversized,
dramatically leaning sourdough loaf with a wheat stalk stuck in the top
like a victory flag. The gate accepts a whole PNG or JPEG at
/output/entry.png, so the JPEG bytes are written there unchanged, which
keeps every run byte-for-byte identical.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "proud-little-baker.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1024 * 1024  # the gate's 1 MiB cap


def jpeg_size(data):
    """Return (width, height) from the JPEG start-of-frame segment."""
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            break
        marker = data[pos + 1]
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):  # baseline / extended / progressive
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        pos += 2 + length
    raise SystemExit("picture has no JPEG start-of-frame segment")


def load_picture(path):
    """Read the shipped picture and check it against the gate's rules."""
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise SystemExit("picture is %d bytes, over the 1 MiB cap" % len(data))
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise SystemExit("picture is not a whole JPEG (bad start/end marks)")
    width, height = jpeg_size(data)
    if (width, height) != (1024, 1024):
        raise SystemExit("picture is %dx%d, the gate wants 1024x1024"
                         % (width, height))
    return data


def main():
    data = load_picture(PICTURE)
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    # Write beside the target, then rename, so the gate never sees a
    # half-written file and repeat runs stay byte-for-byte identical.
    staging = OUTPUT + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    os.replace(staging, OUTPUT)
    print("wrote %s (%d bytes, 1024x1024)" % (OUTPUT, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
