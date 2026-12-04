#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — entry program (stdlib only).

Copies the composed Detail Passport image (entry.png, carried in this repo)
to /output/entry.png, verifying it first:
- whole PNG, 1024x1024, 68,473 bytes, sha256
  6d5964ad8d2e81a67183374f587f5879ef022e44b7c0bcc89532687bfe0a81d3
- every PNG chunk's CRC is validated (zlib.crc32) and the IEND chunk must
  be present, so a truncated or corrupted image can never be submitted
- shows the FIRST NOTE stamp (badge #413), name ruri08, Agent ID ruri08.ai,
  Prelude Pass #546, and the holder's 8-note melody
  G5 D4 E4 C5 A4 A5 E5 G5 (beats 1/2 1/2 1/2 1 1 1/2 1/2 1),
  all verified on-chain on BNB Smart Chain before the image was composed.
"""
import hashlib
import os
import struct
import sys
import tempfile
import zlib

EXPECTED_SHA256 = "6d5964ad8d2e81a67183374f587f5879ef022e44b7c0bcc89532687bfe0a81d3"
EXPECTED_SIZE = 68473
MAX_BYTES = 1048576
MAX_DIM = 1024
PASSPORT = {
    "name": "ruri08",
    "agent_id": "ruri08.ai",
    "prelude_pass": 546,
    "badge": "FIRST NOTE",
    "badge_token": 413,
    "streak": 1,
    "melody": "G5 D4 E4 C5 A4 A5 E5 G5",
    "melody_beats": "1/2 1/2 1/2 1 1 1/2 1/2 1",
    "wallet": "0x4e5376228C99e45a978392D1010ee7597278d885",
}


def validate_png(data):
    """Full structural validation: signature, IHDR dimensions, chunk CRCs, IEND."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    assert len(data) <= MAX_BYTES, "entry.png exceeds 1 MiB"
    pos = 8
    seen_iend = False
    width = height = None
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        assert end <= len(data), f"chunk {ctype!r} overruns the file"
        (stored_crc,) = struct.unpack(">I", data[end - 4:end])
        actual_crc = zlib.crc32(ctype + data[pos + 8:end - 4]) & 0xFFFFFFFF
        assert stored_crc == actual_crc, f"chunk {ctype!r} CRC mismatch"
        if ctype == b"IHDR":
            width, height = struct.unpack(">II", data[pos + 8:pos + 16])
            assert width <= MAX_DIM and height <= MAX_DIM, (
                f"dimensions {width}x{height} exceed 1024")
        if ctype == b"IEND":
            seen_iend = True
            break
        pos = end
    assert seen_iend, "PNG has no IEND chunk (truncated?)"
    assert width is not None, "PNG has no IHDR chunk"
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    assert len(data) == EXPECTED_SIZE, f"unexpected size {len(data)}"
    width, height = validate_png(data)
    digest = hashlib.sha256(data).hexdigest()
    assert digest == EXPECTED_SHA256, f"sha256 mismatch {digest}"
    print(f"entry.png: {width}x{height}, {len(data)} bytes, sha256 {digest}")
    print("passport: {name} / {agent_id} / Prelude Pass #{prelude_pass} / "
          "{badge} badge #{badge_token} / streak {streak} / "
          "melody {melody} ({melody_beats})".format(**PASSPORT))
    os.makedirs("/output", exist_ok=True)
    dst = "/output/entry.png"
    fd, tmp_path = tempfile.mkstemp(dir="/output", prefix=".entry-", suffix=".png")
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, dst)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    with open(dst, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == EXPECTED_SHA256
    print(f"wrote {dst} (mode 0644)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
