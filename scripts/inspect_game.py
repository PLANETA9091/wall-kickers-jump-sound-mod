#!/usr/bin/env python3
"""Inspect KumoGame catalog v2: sequential property parse, sprite objects,
ptex/panims headers."""
import collections
import glob
import gzip
import os
import re
import struct
import zipfile

APK = "work/wk_merged.apk"
DECODE = "work/wk/build/decode/assets/Media"

NAME_RE = re.compile(rb"\x04\x00\x00\x00name\x00{8}\x01\x00\x00\x00")
SRC_RE = re.compile(rb"\x03\x00\x00\x00src\x00{8}\x01\x00\x00\x00\x28\x00\x00\x00[0-9a-f]{40}")


def load_catalog():
    p = os.path.join(DECODE, "project.pgame")
    raw = open(p, "rb").read() if os.path.exists(p) else zipfile.ZipFile(APK).read("assets/Media/project.pgame")
    return gzip.decompress(raw)


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def get_str_after(data, off, lenpos):
    ln = u32(data, lenpos)
    return data[lenpos + 4: lenpos + 4 + ln]


def find_file(fname):
    for sub in ("Texture Groups", "Anims", "Samples", "Music", "Levels", "Font", "Shaders"):
        p = os.path.join(DECODE, sub, fname)
        if os.path.exists(p):
            return p
    hits = glob.glob(os.path.join(DECODE, "**", fname), recursive=True)
    return hits[0] if hits else None


def hexdump(data, n=128, off=0):
    for i in range(off, min(off + n, len(data)), 16):
        row = data[i:i + 16]
        print(f"{i:06x}  " + " ".join(f"{b:02x}" for b in row) + "  " +
              "".join(chr(b) if 32 <= b < 127 else "." for b in row))


def main():
    data = load_catalog()

    # 1. all name-property values (clean, length-sliced)
    names = []  # (offset, value)
    for m in NAME_RE.finditer(data):
        lp = m.end()
        names.append((m.start(), get_str_after(data, lp, lp)))
    print(f"name properties: {len(names)}")

    # 2. all src properties: sha1(40) then len+file
    srcs = {}
    for m in SRC_RE.finditer(data):
        lp = m.end()
        ln = u32(data, lp)
        fname = data[lp + 4: lp + 4 + ln].decode("ascii", "replace")
        if re.fullmatch(r"[0-9a-zA-Z_.-]+", fname):
            srcs[m.start()] = fname
    print(f"src properties: {len(srcs)}")

    # 3. pair name->src: src occurring within 400 bytes after name start
    pairs = {}
    for off, val in names:
        nxt = [o for o in srcs if off < o < off + 400]
        if nxt:
            pairs.setdefault(val.decode("ascii", "replace"), srcs[min(nxt)])
    print(f"paired name->src: {len(pairs)}")
    exts = collections.Counter(os.path.splitext(f)[1] for f in pairs.values())
    print("paired file types:", dict(exts))

    kws = ("gift", "prize", "spin", "box", "crate", "chest", "case", "win",
           "unlock", "reward", "item", "skin", "open", "confetti", "star", "coin")
    hits = {n: f for n, f in pairs.items() if any(k in n.lower() for k in kws)}
    print(f"\nprize-related paired entries ({len(hits)}):")
    for n in sorted(hits):
        p = find_file(hits[n])
        sz = os.path.getsize(p) if p else -1
        print(f"  {n:<46} -> {hits[n]:<26} ({sz} B)")

    # 4. all name values containing prize-ish words (even without src pair)
    print("\nprize-ish name values (all):")
    allv = sorted({v.decode("ascii", "replace") for _, v in names
                   if any(k in v.decode("ascii", "replace").lower() for k in kws)})
    print("  " + "\n  ".join(allv[:80]))

    # 5. headers of ptex/panims
    for fname in ("winaprize.ptex",):
        p = find_file(fname)
        if p:
            d = open(p, "rb").read()
            print(f"\n== {p} ({len(d)} B)")
            try:
                u = gzip.decompress(d)
                print(f"    gz -> {len(u)} B; head:")
                hexdump(u, 128)
            except Exception:
                hexdump(d, 128)

    anims = sorted(glob.glob(os.path.join(DECODE, "Anims", "*.panims")))
    if anims:
        d = open(anims[0], "rb").read()
        print(f"\n== {anims[0]} ({len(d)} B)")
        try:
            u = gzip.decompress(d)
            print(f"    gz -> {len(u)} B; head:")
            hexdump(u, 160)
        except Exception:
            hexdump(d, 160)


if __name__ == "__main__":
    main()
