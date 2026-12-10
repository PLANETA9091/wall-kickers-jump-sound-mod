#!/usr/bin/env python3
"""Find sprite objects (name + textureGroup + numeric props) for prize assets."""
import glob
import gzip
import os
import re
import struct
import zipfile

APK = "work/wk_merged.apk"
DECODE = "work/wk/build/decode/assets/Media"

NAME_RE = re.compile(rb"\x04\x00\x00\x00name\x00{8}\x01\x00\x00\x00")
TG_RE = re.compile(rb"\x0c\x00\x00\x00textureGroup\x00{8}\x01\x00\x00\x00")
PROP_RE = re.compile(rb"([\x04-\x20])\x00\x00\x00([a-zA-Z_]{1,20})\x00{8}(\x01|\x04)\x00\x00\x00")


def load_catalog():
    p = os.path.join(DECODE, "project.pgame")
    raw = open(p, "rb").read() if os.path.exists(p) else zipfile.ZipFile(APK).read("assets/Media/project.pgame")
    return gzip.decompress(raw)


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def read_value(data, off, typ):
    """value starts right after type field; returns (value_bytes, next_off)"""
    if typ == 1:
        ln = u32(data, off)
        return data[off + 4: off + 4 + ln], off + 4 + ln
    if typ == 4:
        ln = u32(data, off)
        return data[off + 4: off + 4 + ln], off + 4 + ln
    return b"?", off


def list_texture_groups():
    d = os.path.join(DECODE, "Texture Groups")
    for f in sorted(os.listdir(d)):
        print(f"    {f}  {os.path.getsize(os.path.join(d, f))} B")


def main():
    data = load_catalog()

    # name values with offsets
    names = []
    for m in NAME_RE.finditer(data):
        ln = u32(data, m.end())
        names.append((m.start(), data[m.end() + 4: m.end() + 4 + ln].decode("ascii", "replace")))

    # textureGroup values with offsets
    tgs = []
    for m in TG_RE.finditer(data):
        ln = u32(data, m.end())
        tgs.append((m.start(), data[m.end() + 4: m.end() + 4 + ln].decode("ascii", "replace")))
    print(f"textureGroup props: {len(tgs)}")
    print("texture groups in catalog:", sorted({g for _, g in tgs}))
    print("files in Texture Groups/:")
    list_texture_groups()

    # pair each textureGroup with nearest preceding name
    print("\nsprites (name -> group), prize-related:")
    for off, g in tgs:
        prev = [(o, n) for o, n in names if o < off]
        if not prev:
            continue
        o, n = prev[-1]
        if off - o > 600:
            continue
        if any(k in n.lower() for k in ("gift", "prize", "spin", "coin", "confetti", "box", "effect")):
            print(f"  {n:<46} -> {g}")

    # full dump of one sprite object: the Win A Prize Prize
    tgt = None
    for o, n in names:
        if n == "WJ - UI - Win A Prize Prize":
            tgt = o
    print(f"\n== object dump around 'WJ - UI - Win A Prize Prize' @ {tgt and hex(tgt)}")
    if tgt:
        seg = data[tgt - 16: tgt + 560]
        for i in range(0, len(seg), 16):
            row = seg[i:i + 16]
            print(f"{tgt - 16 + i:06x}  " + " ".join(f"{b:02x}" for b in row) + "  " +
                  "".join(chr(b) if 32 <= b < 127 else "." for b in row))

    # decode props in that window
    print("\n== decoded props in window:")
    if tgt:
        for m in PROP_RE.finditer(data, tgt - 16, tgt + 560):
            klen = m.group(1)[0]
            key = m.group(2).decode()
            typ = m.group(3)[0]
            # key length is given by first byte of match? group(1) is the length field's first byte
            vo = m.end()
            v, no = read_value(data, vo, typ)
            try:
                print(f"  key={key!r} len={klen} type={typ} value={v[:40]!r}")
            except Exception:
                print(f"  key={key!r} type={typ} (binary {len(v)}B)")


if __name__ == "__main__":
    main()
