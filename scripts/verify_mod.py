#!/usr/bin/env python3
"""Verify the built Wall Kickers mod APK (used locally and in CI).

Checks:
  - package id is the .mod id, label is the mod label, version preserved
  - signature valid and made with our keystore
  - every jump sample inside the APK is byte-identical to the mod clip
  - zip sanity: resources.arsc stored uncompressed, .so stored
"""
import argparse
import gzip
import json
import os
import re
import subprocess
import sys
import zipfile

JUMP_RE = re.compile(
    rb'name\x00{8}\x01\x00\x00\x00(.{4})([^\x00]+)\x03\x00\x00\x00src\x00{8}\x01\x00\x00\x00'
    rb'\x28\x00\x00\x00([0-9a-f]{40})(.{4})([0-9]+\.m4a)'
)
EXCLUDE = {"jumpy_monkey_death", "jungle_jumps"}
ORIG_PKG = "com.kumobius.android.walljumper"
MOD_PKG = "com.kumobius.android.walljumper.mod"
MOD_LABEL = "Wall Kickers Z MOD"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", required=True)
    ap.add_argument("--original", required=True, help="original merged APK")
    ap.add_argument("--clip", help="single clip m4a (single-clip mode)")
    ap.add_argument("--hashes", help="sample_hashes.json from build (per-sample mode)")
    ap.add_argument("--keystore", required=True)
    ap.add_argument("--ks-pass", required=True)
    ap.add_argument("--apksigner", required=True)
    ap.add_argument("--aapt2", required=True)
    ap.add_argument("--report", help="write JSON report to this path")
    args = ap.parse_args()

    fails = []

    # 1. badging
    badging = subprocess.run(
        [args.aapt2, "dump", "badging", args.apk], capture_output=True, text=True
    ).stdout
    pkg = re.search(r"package: name='([^']+)'", badging)
    ver = re.search(r"versionCode='([^']+)'", badging)
    label = re.search(r"application-label:'([^']*)'", badging)
    print("package:", pkg.group(1) if pkg else None)
    print("versionCode:", ver.group(1) if ver else None)
    print("label:", label.group(1) if label else None)
    if not pkg or pkg.group(1) != MOD_PKG:
        fails.append(f"package is {pkg and pkg.group(1)}, expected {MOD_PKG}")
    if not label or label.group(1) != MOD_LABEL:
        fails.append(f"label is {label and label.group(1)!r}, expected {MOD_LABEL!r}")
    if not ver or ver.group(1) != "29":
        fails.append(f"versionCode changed: {ver and ver.group(1)}")

    # 2. signature
    r = subprocess.run(
        [args.apksigner, "verify", "--print-certs", "--verbose", args.apk],
        capture_output=True, text=True,
    )
    print(r.stdout[-1500:])
    if r.returncode != 0:
        fails.append("apksigner verify failed")
    if "CN=WallKickers Mod" not in r.stdout:
        fails.append("certificate CN mismatch")

    # 3. jump samples replaced with clip bytes
    zo = zipfile.ZipFile(args.original)
    raw = zo.read("assets/Media/project.pgame")
    catalog = gzip.decompress(raw)
    files = sorted({
        m.group(5).decode() for m in JUMP_RE.finditer(catalog)
        if m.group(2).decode() not in EXCLUDE and "jump" in m.group(2).decode().lower()
    })
    import hashlib
    if args.hashes:
        with open(args.hashes) as fh:
            expected = json.load(fh)
    else:
        single = open(args.clip, "rb").read()
    with zipfile.ZipFile(args.apk) as z:
        names = set(z.namelist())
        missing = [f for f in files if f"assets/Media/Samples/{f}" not in names]
        if args.hashes:
            diff = [f for f in files if f"assets/Media/Samples/{f}" in names
                    and hashlib.sha256(z.read(f"assets/Media/Samples/{f}")).hexdigest()
                    != expected.get(f)]
        else:
            diff = [f for f in files if f"assets/Media/Samples/{f}" in names
                    and z.read(f"assets/Media/Samples/{f}") != single]
        # audio codec check from actual patched entries shipped in the APK
        info = []
        for pf in files[:3]:
            p = f"assets/Media/Samples/{pf}"
            if p not in names:
                continue
            ci = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,sample_rate,channels",
                 "-of", "default=noprint_wrappers=1:nokey=1", "-"],
                input=z.read(p), capture_output=True,
            ).stdout.decode().split()
            if not info:
                info = ci
            if "aac" not in ci:
                fails.append(f"codec check failed for {pf}: {ci}")
        # extra assets (full-path keys in the hashes file) must match byte-for-byte
        extra_keys = [k for k in expected if "/" in k] if args.hashes else []
        extra_bad = []
        for k in extra_keys:
            if k not in names:
                extra_bad.append(k + " (missing)")
            elif hashlib.sha256(z.read(k)).hexdigest() != expected[k]:
                extra_bad.append(k)
        # original non-jump samples must be untouched
        others = sorted({
            m.group(5).decode() for m in JUMP_RE.finditer(catalog)
            if m.group(2).decode() in EXCLUDE
        })
        untouched = True
        for f in others:
            for prefix in ("assets/Media/Samples/", "assets/Media/Music/"):
                if f"{prefix}{f}" in names and f"{prefix}{f}" in zo.namelist():
                    if z.read(f"{prefix}{f}") != zo.read(f"{prefix}{f}"):
                        untouched = False
                    break
        arsc_stored = z.getinfo("resources.arsc").compress_type == zipfile.ZIP_STORED
        sos = [n for n in names if n.endswith(".so")]
        so_stored = all(z.getinfo(n).compress_type == zipfile.ZIP_STORED for n in sos)
        total = len(z.namelist())

    print(f"jump samples: {len(files)} | missing: {len(missing)} | differing: {len(diff)}")
    print(f"extra assets: {len(extra_keys)} | bad: {len(extra_bad)}")
    if extra_bad:
        fails.append("extra assets not verified: " + ", ".join(extra_bad[:5]))
    print(f"clip codec: {info}")
    print(f"excluded samples untouched: {untouched}")
    print(f"resources.arsc stored: {arsc_stored} | .so stored: {so_stored} ({len(sos)} libs)")
    print(f"zip entries total: {total}")
    if missing or diff:
        fails.append("jump samples not fully replaced")
    if "aac" not in info:
        fails.append(f"shipped clip codec check failed: {info}")
    if not arsc_stored:
        fails.append("resources.arsc is compressed")
    if not so_stored:
        fails.append(".so libs are compressed")

    # 4. report
    report = {
        "package": pkg.group(1) if pkg else None,
        "versionCode": ver.group(1) if ver else None,
        "label": label.group(1) if label else None,
        "jump_samples_replaced": len(files) - len(missing) - len(diff),
        "jump_samples_total": len(files),
        "mode": "per-sample-random" if args.hashes else "single-clip",
        "extra_assets": len(extra_keys),
        "clip_codec": "+".join(info),
        "zip_entries": total,
        "ok": not fails,
        "failures": fails,
    }
    if args.report:
        with open(args.report, "w") as fh:
            json.dump(report, fh, indent=1)
    print(json.dumps(report, indent=1))
    if fails:
        sys.exit("VERIFY FAILED: " + "; ".join(fails))
    print("VERIFY OK")


if __name__ == "__main__":
    main()
