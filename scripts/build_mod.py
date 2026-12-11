#!/usr/bin/env python3
"""Build the Wall Kickers jump-sound mod APK.

Steps:
  1. Read assets/Media/project.pgame (gzip) from the original merged APK,
     parse the catalog and resolve every *_jump* sample file name.
  2. Encode the prepared clip (~1 s WAV) to AAC m4a (44.1 kHz mono).
  3. Patch those entries inside a copy of the APK (zip CLI update,
     everything else stays byte-identical).
  4. apktool decode -> change package id + app label -> build.
  5. zipalign (16 KiB page alignment for uncompressed .so) and sign
     with our own keystore.
"""
import argparse
import gzip
import json
import os
import re
import shutil
import subprocess
import sys

import zipfile

JUMP_RE = re.compile(
    rb'name\x00{8}\x01\x00\x00\x00(.{4})([^\x00]+)\x03\x00\x00\x00src\x00{8}\x01\x00\x00\x00'
    rb'\x28\x00\x00\x00([0-9a-f]{40})(.{4})([0-9]+\.m4a)'
)
# not jump-SFX: a death sound and a music track that merely contain "jump"
EXCLUDE = {"jumpy_monkey_death", "jungle_jumps"}

ORIG_PKG = "com.kumobius.android.walljumper"
MOD_PKG = "com.kumobius.android.walljumper.mod"
MOD_LABEL = "Wall Kickers Z MOD"


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    r = subprocess.run(cmd, stderr=subprocess.STDOUT, **kw)
    if r.returncode != 0:
        sys.exit(f"command failed ({r.returncode}): {cmd}")


def parse_jump_files(apk: str) -> list[dict]:
    with zipfile.ZipFile(apk) as z:
        raw = z.read("assets/Media/project.pgame")
    data = gzip.decompress(raw)
    out = []
    for m in JUMP_RE.finditer(data):
        name = m.group(2).decode()
        if name in EXCLUDE or "jump" not in name.lower():
            continue
        out.append({"name": name, "file": m.group(5).decode()})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", required=True, help="original merged APK")
    ap.add_argument("--clip", help="single prepared clip WAV (same audio for every sample)")
    ap.add_argument("--clip-dir", dest="clip_dir",
                    help="directory with clip_*.wav: sample i gets clip (i mod n)")
    ap.add_argument("--assets-dir", dest="assets_dir",
                    help="directory staged verbatim into the APK (relative paths = apk paths)")
    ap.add_argument("--out", required=True, help="output mod APK path")
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--apktool", required=True, help="path to apktool.jar")
    ap.add_argument("--zipalign", required=True)
    ap.add_argument("--apksigner", required=True)
    ap.add_argument("--keystore", required=True)
    ap.add_argument("--ks-pass", required=True)
    args = ap.parse_args()

    wd = os.path.abspath(args.workdir)
    os.makedirs(wd, exist_ok=True)

    # 1+2. catalog + clip encoding (single clip or per-sample clip dir)
    jumps = parse_jump_files(args.apk)
    files = sorted({j["file"] for j in jumps})
    print(f"jump samples to patch: {len(files)} (from {len(jumps)} catalog entries)")
    if not args.clip and not args.clip_dir:
        sys.exit("need --clip or --clip-dir")
    import glob as _glob
    import hashlib
    clip_bytes = []
    if args.clip_dir:
        wavs = sorted(_glob.glob(os.path.join(args.clip_dir, "clip_*.wav")))
        if not wavs:
            sys.exit(f"no clip_*.wav in {args.clip_dir}")
        cmdir = os.path.join(wd, "clips")
        shutil.rmtree(cmdir, ignore_errors=True)
        os.makedirs(cmdir)
        for i, w in enumerate(wavs):
            m4a = os.path.join(cmdir, f"clip_{i:04d}.m4a")
            run([
                "ffmpeg", "-v", "error", "-y", "-i", w,
                "-c:a", "aac", "-b:a", "48k", "-ar", "44100", "-ac", "1",
                "-movflags", "+faststart", m4a,
            ])
            clip_bytes.append(open(m4a, "rb").read())
        print(f"clip dir: {len(clip_bytes)} clips, sample i <- clip (i mod {len(clip_bytes)})")
    else:
        clip_m4a = os.path.join(wd, "jump_clip.m4a")
        run([
            "ffmpeg", "-v", "error", "-y", "-i", args.clip,
            "-c:a", "aac", "-b:a", "48k", "-ar", "44100", "-ac", "1",
            "-movflags", "+faststart", clip_m4a,
        ])
        clip_bytes = [open(clip_m4a, "rb").read()]
        print(f"clip m4a: {len(clip_bytes[0])} bytes")

    # 3. patch sample entries via zip CLI update (other entries untouched)
    stage = os.path.join(wd, "zipstage")
    shutil.rmtree(stage, ignore_errors=True)
    staged = []
    hashes = {}
    for i, f in enumerate(files):
        b = clip_bytes[i % len(clip_bytes)]
        dst = os.path.join(stage, "assets", "Media", "Samples", f)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as fh:
            fh.write(b)
        staged.append(os.path.relpath(dst, stage))
        hashes[f] = hashlib.sha256(b).hexdigest()
    # extra assets (textures, prize sounds...) staged verbatim by relative path
    extras = 0
    if args.assets_dir:
        base = os.path.abspath(args.assets_dir)
        for root, _, fns in os.walk(base):
            for fn in sorted(fns):
                src = os.path.join(root, fn)
                rel = os.path.relpath(src, base).replace(os.sep, "/")
                dst = os.path.join(stage, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                b = open(src, "rb").read()
                with open(dst, "wb") as fh:
                    fh.write(b)
                staged.append(rel)
                hashes[rel] = hashlib.sha256(b).hexdigest()
                extras += 1
        if extras:
            print(f"extra assets staged: {extras}")
    audio_apk = os.path.join(wd, "audio_patched.apk")
    shutil.copy(args.apk, audio_apk)
    run(["zip", "-q", audio_apk, *staged], cwd=stage)
    # confirm the patch landed
    with zipfile.ZipFile(audio_apk) as z:
        patched = sum(
            1 for f in files
            if hashlib.sha256(z.read(f"assets/Media/Samples/{f}")).hexdigest() == hashes[f]
        )
        extra_patched = sum(
            1 for k, v in hashes.items() if "/" in k
            if hashlib.sha256(z.read(k)).hexdigest() == v
        )
    print(f"patched inside apk: {patched}/{len(files)}")
    if patched != len(files):
        sys.exit("audio patch incomplete")
    if extras and extra_patched != extras:
        sys.exit(f"extra asset patch incomplete: {extra_patched}/{extras}")
    with open(os.path.join(wd, "sample_hashes.json"), "w") as fh:
        json.dump(hashes, fh, indent=1, sort_keys=True)
    print(f"wrote sample_hashes.json ({len(hashes)} entries)")

    # 4. apktool decode / manifest+label edit / build
    dec = os.path.join(wd, "decode")
    shutil.rmtree(dec, ignore_errors=True)
    run(["java", "-jar", args.apktool, "d", "-f", "-o", dec, audio_apk])

    man = os.path.join(dec, "AndroidManifest.xml")
    xml = open(man, encoding="utf-8").read()
    assert f'package="{ORIG_PKG}"' in xml, "unexpected manifest package"
    # provider authorities / custom permissions embedding the original package
    # would conflict with the installed original game -> rewrite them FIRST
    # (the bare package attribute has no trailing dot, so it is not touched).
    xml, n_auth = re.subn(f'"{ORIG_PKG}\\.', f'"{MOD_PKG}.', xml)
    # then rename the applicationId itself
    xml = xml.replace(f'package="{ORIG_PKG}"', f'package="{MOD_PKG}"')
    open(man, "w", encoding="utf-8").write(xml)
    print("manifest package ->", MOD_PKG)
    print(f"rewritten package-prefixed identifiers (authorities/permissions): {n_auth}")
    assert n_auth >= 5, f"expected >=5 authorities/permission refs, got {n_auth}"
    assert f'package="{MOD_PKG}"' in xml and MOD_PKG + ".mod" not in xml, "package rename went wrong"

    label_re = re.compile(r'(@string/\w+)')
    mlabel = re.search(r'<application[^>]*android:label="([^"]+)"', xml)
    label_ref = mlabel.group(1) if mlabel else None
    print("application label ref:", label_ref)
    if label_ref and label_ref.startswith("@string/"):
        sname = label_ref.split("/", 1)[1]
        import glob
        patched = 0
        for vals in glob.glob(os.path.join(dec, "res", "values*", "strings.xml")):
            s = open(vals, encoding="utf-8").read()
            s2, n = re.subn(
                rf'(<string name="{sname}"[^>]*>)[^<]*(</string>)',
                rf"\g<1>{MOD_LABEL}\g<2>", s, count=1,
            )
            if n:
                open(vals, "w", encoding="utf-8").write(s2)
                patched += 1
        assert patched >= 1, f"label string {sname} not found in any strings.xml"
        print(f"label string {sname} -> {MOD_LABEL} in {patched} locales")
    else:
        # label is a literal in the manifest
        xml = re.sub(r'(<application[^>]*android:label=")[^"]*(")', rf"\g<1>{MOD_LABEL}\g<2>", xml, count=1)
        open(man, "w", encoding="utf-8").write(xml)
        print("label literal set in manifest")

    # 4b. CS:GO roulette overlay (smali classes2 + onWindowFocusChanged hook)
    rou = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apply_roulette.py")
    run(["python3", rou, dec])

    unbuilt = os.path.join(wd, "mod_unsigned.apk")
    if os.path.exists(unbuilt):
        os.remove(unbuilt)
    run(["java", "-jar", args.apktool, "b", "-o", unbuilt, dec])

    # 5. zipalign (16 KiB pages for uncompressed .so) + sign
    aligned = os.path.join(wd, "mod_aligned.apk")
    if os.path.exists(aligned):
        os.remove(aligned)
    run([args.zipalign, "-f", "-P", "16", "4", unbuilt, aligned])
    if os.path.exists(args.out):
        os.remove(args.out)
    run([
        args.apksigner, "sign",
        "--ks", args.keystore, "--ks-pass", f"pass:{args.ks_pass}",
        "--ks-key-alias", "modkey", "--key-pass", f"pass:{args.ks_pass}",
        "--out", args.out, aligned,
    ])
    print("signed:", args.out)


if __name__ == "__main__":
    main()
