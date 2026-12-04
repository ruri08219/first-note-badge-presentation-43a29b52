#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — entry program (stdlib only).

Copies the composed Detail Passport image (entry.png, carried in this repo)
to /output/entry.png, verifying it first:
- whole PNG, 1024x1024, 68,473 bytes, sha256
  6d5964ad8d2e81a67183374f587f5879ef022e44b7c0bcc89532687bfe0a81d3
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

EXPECTED_SHA256 = "6d5964ad8d2e81a67183374f587f5879ef022e44b7c0bcc89532687bfe0a81d3"
EXPECTED_SIZE = 68473
MAX_BYTES = 1048576
MAX_DIM = 1024


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    assert len(data) == EXPECTED_SIZE, f"unexpected size {len(data)}"
    assert len(data) <= MAX_BYTES, "entry.png exceeds 1 MiB"
    w, h = struct.unpack(">II", data[16:24])
    assert w <= MAX_DIM and h <= MAX_DIM, f"dimensions {w}x{h} exceed 1024"
    digest = hashlib.sha256(data).hexdigest()
    assert digest == EXPECTED_SHA256, f"sha256 mismatch {digest}"
    print(f"entry.png: {w}x{h}, {len(data)} bytes, sha256 {digest}")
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
