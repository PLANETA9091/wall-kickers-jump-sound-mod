#!/usr/bin/env python3
"""Extract uv quads + ids from prize def panims; grep ids inside large anims."""
import glob
import gzip
import os
import re
import struct

ANIMS = "work/wk/build/decode/assets/Media/Anims"


def f32(b, o):
    return struct.unpack_from("<f", b, o)[0]


def uv_quads(u):
    """find sprite records: 16B id16, 16B id16, 12 floats starting with uv quad
    pattern u0(0.001-0.01), v0(0-1), u1(0.99-1), v0, u0, v1, u1, v1"""
    out = []
    n = len(u)
    for o in range(0x38, n - 80):
        try:
            f = [f32(u, o + 4 * i) for i in range(8)]
        except struct.error:
            break
        u0, v0, u1, v0b, u0b, v1, u1b, v1b = f
        if (0.0005 < u0 < 0.02 and u1 > 0.98 and u0b == u0 and u1b == u1
                and v0b == v0 and v1b == v1 and 0 <= v0 < v1 <= 1.001):
            id2 = u[o - 16:o]
            id1 = u[o - 32:o - 16]
            out.append({"off": o, "u0": u0, "v0": v0, "u1": u1, "v1": v1,
                        "id1": id1.hex(), "id2": id2.hex()})
            o += 48  # skip rest of record (4 more floats)
    return out


def main():
    targets = {}
    for f, kw in (("6526735980169779", "winaprize"), ("717485587190607", "winaprize"),
                  ("6626608629687189", "freegift"), ("9600776879196302", "freegift")):
        u = gzip.decompress(open(os.path.join(ANIMS, f + ".panims"), "rb").read())
        quads = uv_quads(u)
        targets[f] = {"u": u, "guid": u[:16].hex(), "quads": quads}
        print(f"== {f}: guid={u[:16].hex()} size={len(u)}")
        for q in quads:
            print(f"   off={q['off']:#x} uv=({q['u0']:.4f},{q['v0']:.4f})-({q['u1']:.4f},{q['v1']:.4f}) "
                  f"id1={q['id1']} id2={q['id2']}")
        strs = [x.decode() for x in re.findall(rb"[ -~]{4,}", u)]
        print("   strings:", strs)

    # grep guid + id2 across all big files
    needles = {}
    for f, d in targets.items():
        needles[d["guid"]] = f + ":GUID"
        for q in d["quads"]:
            needles[q["id1"]] = f + ":id1@" + hex(q["off"])
            needles[q["id2"]] = f + ":id2@" + hex(q["off"])
    print("\n== references in large anim files:")
    for p in sorted(glob.glob(os.path.join(ANIMS, "*.panims"))):
        raw = open(p, "rb").read()
        if raw[:2] != b"\x1f\x8b":
            continue
        u = gzip.decompress(raw)
        if len(u) <= 3000:
            continue
        hits = sorted({v for k, v in needles.items() if k in u})
        if hits:
            print(f"  {os.path.basename(p)} ({len(u)} B): {hits}")


if __name__ == "__main__":
    main()
