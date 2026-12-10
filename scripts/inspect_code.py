#!/usr/bin/env python3
"""Check for embedded scripts (code properties), WJScenarios.dat, controllers.json
and the prize effect objects in the catalog."""
import glob
import gzip
import os
import re
import struct
import zipfile

APK = "work/wk_merged.apk"
DECODE = "work/wk/build/decode/assets/Media"
CODE_RE = re.compile(rb"\x04\x00\x00\x00code\x00{8}\x01\x00\x00\x00")
NAME_RE = re.compile(rb"\x04\x00\x00\x00name\x00{8}\x01\x00\x00\x00")


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def catalog():
    p = os.path.join(DECODE, "project.pgame")
    raw = open(p, "rb").read() if os.path.exists(p) else zipfile.ZipFile(APK).read("assets/Media/project.pgame")
    return gzip.decompress(raw)


def main():
    data = catalog()

    # 1. code properties: sizes and samples
    tot, sizes = 0, []
    for m in CODE_RE.finditer(data):
        ln = u32(data, m.end())
        tot += ln
        sizes.append((ln, m.start()))
    sizes.sort(reverse=True)
    print(f"code props: {len(sizes)}, total bytes {tot}, largest: {sizes[:5]}")
    for ln, off in sizes[:3]:
        v = data[off + 20: off + 20 + min(ln, 400)]
        print(f"--- code @ {off:#x} len={ln}")
        try:
            print(v.decode("utf-8", "replace")[:380])
        except Exception as e:
            print("binary:", v[:80].hex())

    # 2. WJScenarios.dat + controllers.json
    for f in ("WJScenarios.dat", "controllers.json"):
        p = os.path.join(DECODE, f)
        if not os.path.exists(p):
            hits = glob.glob(os.path.join(DECODE, "**", f), recursive=True)
            p = hits[0] if hits else None
        if not p:
            print(f"\n{f}: NOT FOUND (checking apk)")
            try:
                b = zipfile.ZipFile(APK).read(f"assets/Media/{f}")
            except Exception:
                print("  not in apk either")
                continue
        else:
            b = open(p, "rb").read()
        print(f"\n{f}: {len(b)} B head: {b[:60]!r}")
        if b[:2] == b"\x1f\x8b":
            u = gzip.decompress(b)
            print(f"  gz -> {len(u)} B head: {u[:200]!r}")

    # 3. prize effect objects: dump all props after name
    for target in ("WJ - Win A Prize Effect", "WJ - Free Gift Effect",
                   "WJ - UI - Win A Prize Prize", "Spinner", "WJ - Confetti"):
        off = data.find(b"\x04\x00\x00\x00name\x00{8}\x01\x00\x00\x00".replace(b"{8}", b"") if False else
                        b"X")  # placeholder
    # simpler: iterate names, find target, decode following props until next name
    name_pos = []
    for m in NAME_RE.finditer(data):
        ln = u32(data, m.end())
        name_pos.append((m.start(), data[m.end() + 4: m.end() + 4 + ln].decode("ascii", "replace")))
    PROP_RE = re.compile(rb"([\x04-\x20])\x00\x00\x00([a-zA-Z_]{1,20})\x00{8}(\x01|\x04)\x00\x00\x00")
    for target in ("WJ - Win A Prize Effect", "WJ - UI - Win A Prize Prize", "Spinner"):
        for i, (o, n) in enumerate(name_pos):
            if n != target:
                continue
            end = name_pos[i + 1][0] if i + 1 < len(name_pos) else len(data)
            print(f"\n== {target} (props between {o:#x}..{end:#x}, {end-o} B)")
            for m in PROP_RE.finditer(data, o, min(end, o + 3000)):
                typ = m.group(3)[0]
                vo = m.end()
                ln = u32(data, vo)
                v = data[vo + 4: vo + 4 + ln]
                if typ == 4:
                    print(f"   {m.group(2).decode():<24} = {v.decode('ascii', 'replace')!r}")
                else:
                    s = v.decode("utf-8", "replace")
                    if len(s) > 90:
                        s = s[:90] + "..."
                    print(f"   {m.group(2).decode():<24} = {s!r}")


if __name__ == "__main__":
    main()
