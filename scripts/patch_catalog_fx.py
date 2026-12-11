#!/usr/bin/env python3
"""Tune prize effect particle emitters in project.pgame (catalog).

The gift/confetti effects are catalog emitters with numeric properties stored
as length-prefixed strings. We patch same-length values only (safe, offsets
unchanged):
  gravityY: -300 -> -140   (floatier fall)
  lifetime:  1.0 ->  2.5   (longer burst)
  angularVelocity: 0.0 -> 9.0  (spinning confetti)
Only inside the named effect objects.
"""
import gzip
import os
import re
import shutil
import struct

CAT = "work/wk/build/decode/assets/Media/project.pgame"
OUT = "work/csgo_assets/assets/Media/project.pgame"

EFFECTS = {
    "WJ - Win A Prize Effect", "WJ - Free Gift Effect",
    "WJ - Confetti", "WJ - Coin Explode",
}
PATCH = {
    "gravityY": ("-300", "-140"),
    "lifetime": ("1.0", "2.5"),
    "angularVelocity": ("0.0", "9.0"),
}


def find_objects(data):
    NAME_RE = re.compile(rb"\x04\x00\x00\x00name\x00{8}\x01\x00\x00\x00")
    pos = []
    for m in NAME_RE.finditer(data):
        ln = struct.unpack_from("<I", data, m.end())[0]
        pos.append((m.start(), data[m.end() + 4: m.end() + 4 + ln].decode("ascii", "replace")))
    return pos


def main():
    raw = open(CAT, "rb").read()
    data = gzip.decompress(raw)
    n_names0 = len(find_objects(data))
    pos = find_objects(data)
    edits = 0
    out = bytearray(data)
    for i, (off, name) in enumerate(pos):
        if name not in EFFECTS:
            continue
        end = pos[i + 1][0] if i + 1 < len(pos) else len(data)
        seg = bytearray(out[off:end])
        for key, (old, new) in PATCH.items():
            pat = struct.pack("<I", len(key)) + key.encode() + b"\x00" * 8
            j = seg.find(pat)
            while j != -1:
                # type(4) + len(4) + value (type 1 = string, 4 = number-as-string)
                typ = struct.unpack_from("<I", seg, j + len(pat))[0]
                if typ in (1, 4):
                    ln = struct.unpack_from("<I", seg, j + len(pat) + 4)[0]
                    vo = j + len(pat) + 8
                    val = bytes(seg[vo:vo + ln])
                    if val == old.encode():
                        assert len(new) == len(old), (key, old, new)
                        seg[vo:vo + ln] = new.encode()
                        edits += 1
                        print(f"  {name}: {key} {old} -> {new}")
                j = seg.find(pat, j + 1)
        out[off:end] = seg
    blob = gzip.compress(bytes(out), 9)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "wb").write(blob)
    print(f"edits: {edits}, catalog {len(data)} -> {len(out)} B (gz {len(blob)} B)")

    # sanity: re-parse names
    n_names1 = len(find_objects(bytes(out)))
    assert n_names0 == n_names1, "object count changed!"
    print(f"sanity: {n_names1} objects, unchanged")


if __name__ == "__main__":
    main()
