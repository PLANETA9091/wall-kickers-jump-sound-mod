#!/usr/bin/env python3
"""Synthesize CS:GO-style sounds for the crate opening:
  - spin%1..spin%13: mechanical roulette ticks (13 variants)
  - ui_giftsplosion: case-open (latch clicks + whoosh + reveal chime)
Encodes to AAC 44100 mono (same params as original samples) into the assets dir.
Resolves catalog name -> sample filename from project.pgame.
"""
import gzip
import os
import re
import struct
import subprocess
import wave

import numpy as np

APK = "work/wk_merged.apk"
DECODE = "work/wk/build/decode/assets/Media"
OUTDIR = "work/csgo_assets/assets/Media/Samples"
SR = 44100

NAME_RE = re.compile(rb"\x04\x00\x00\x00name\x00{8}\x01\x00\x00\x00")
SRC_RE = re.compile(rb"\x03\x00\x00\x00src\x00{8}\x01\x00\x00\x00\x28\x00\x00\x00[0-9a-f]{40}")


def catalog_map():
    p = os.path.join(DECODE, "project.pgame")
    raw = open(p, "rb").read() if os.path.exists(p) else gzip.decompress(
        __import__("zipfile").ZipFile(APK).read("assets/Media/project.pgame"))
    data = gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw
    names = []
    for m in NAME_RE.finditer(data):
        ln = struct.unpack_from("<I", data, m.end())[0]
        names.append((m.start(), data[m.end() + 4: m.end() + 4 + ln].decode("ascii", "replace")))
    out = {}
    for m in SRC_RE.finditer(data):
        lp = m.end()
        ln = struct.unpack_from("<I", data, lp)[0]
        fname = data[lp + 4: lp + 4 + ln].decode("ascii", "replace")
        if not re.fullmatch(r"[0-9]+\.m4a", fname):
            continue
        prev = [(o, n) for o, n in names if o < m.start() and m.start() - o < 400]
        if prev:
            out.setdefault(prev[-1][1], fname)
    return out


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (SR * tau))


def noise(n, seed):
    rng = np.random.default_rng(seed)
    return rng.standard_normal(n)


def hp(x, alpha=0.95):
    y = np.zeros_like(x)
    prev_x = prev_y = 0.0
    for i in range(len(x)):  # simple one-pole highpass via difference
        y[i] = alpha * (prev_y + x[i] - prev_x)
        prev_x, prev_y = x[i], y[i]
    return y


def tick(f0, dur=0.30, tau=0.055, vol=0.75, seed=1):
    n = int(SR * dur)
    out = np.zeros(n)
    # click transient: 4ms hp noise
    cn = int(SR * 0.004)
    out[:cn] += hp(noise(cn, seed))[:cn] * 0.5 * env_exp(cn, 0.003)
    # metallic ping: f0 + partial
    t = np.arange(n) / SR
    out += np.sin(2 * np.pi * f0 * t) * env_exp(n, tau) * 0.55
    out += np.sin(2 * np.pi * f0 * 2.63 * t) * env_exp(n, tau * 0.5) * 0.18
    # low thump for mechanical weight
    out += np.sin(2 * np.pi * 130 * t) * env_exp(n, 0.02) * 0.25
    return np.clip(out * vol, -1, 1)


def giftsplosion():
    dur = 2.3
    n = int(SR * dur)
    out = np.zeros(n)

    def add(sig, at):
        i = int(SR * at)
        out[i:i + len(sig)] += sig[:max(0, n - i)]

    # latch clicks
    add(tick(3100, 0.10, 0.018, 0.55, seed=11), 0.00)
    add(tick(2500, 0.12, 0.022, 0.60, seed=12), 0.10)
    # whoosh: bandpass noise sweep 400->2400 Hz
    wn = noise(int(SR * 0.5), seed=13)
    # crude time-varying bandpass: modulate noise with sweeping sine (ring mod feel)
    t = np.arange(len(wn)) / SR
    sweep = np.sin(2 * np.pi * (300 + 1800 * t / 0.5) * t)
    wenv = np.sin(np.pi * t / 0.5) ** 1.5  # up-down
    add(wn * sweep * wenv * 0.32, 0.22)
    # reveal chime: bell tones
    for freq, at in ((440.0, 0.62), (554.4, 0.74), (659.3, 0.86), (880.0, 1.00)):
        ln = int(SR * 1.1)
        tt = np.arange(ln) / SR
        bell = (np.sin(2 * np.pi * freq * tt) * 0.55
                + np.sin(2 * np.pi * freq * 2 * tt) * 0.22
                + np.sin(2 * np.pi * freq * 3.01 * tt) * 0.10)
        add(bell * env_exp(ln, 0.30) * 0.42, at)
    # shimmer sparkle
    sn = hp(noise(int(SR * 1.2), seed=14), 0.98)
    senv = env_exp(len(sn), 0.45)
    add(sn * senv * 0.10, 0.75)
    # master fade + normalize
    fade = np.ones(n)
    fo = int(SR * 0.25)
    fade[-fo:] = np.linspace(1, 0, fo)
    out *= fade
    out = np.clip(out / max(1e-9, np.max(np.abs(out))) * 0.85, -1, 1)
    return out


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    m = catalog_map()
    # 13 tick variants: spread pitch 1.9-2.7kHz, vary decay/volume
    f0s = np.linspace(1950, 2650, 13)
    jobs = {}
    for i in range(1, 14):
        name = f"spin%{i}"
        if name not in m:
            raise SystemExit(f"catalog missing {name}")
        f0 = f0s[i - 1]
        tau = 0.045 + 0.004 * (i % 5)
        vol = 0.68 + 0.05 * ((i * 7) % 3)
        jobs[m[name]] = tick(f0, tau=tau, vol=vol, seed=100 + i)
    if "ui_giftsplosion" not in m:
        raise SystemExit("catalog missing ui_giftsplosion")
    jobs[m["ui_giftsplosion"]] = giftsplosion()

    for fname, sig in jobs.items():
        wav = os.path.join("/tmp", "cs_" + fname.replace(".m4a", ".wav"))
        write_wav(wav, sig)
        out = os.path.join(OUTDIR, fname)
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", wav,
            "-c:a", "aac", "-b:a", "48k", "-ar", "44100", "-ac", "1",
            "-movflags", "+faststart", out,
        ], check=True)
        print(f"{fname}: {os.path.getsize(out)} B  ({len(sig)/SR:.2f}s)")
    print("done:", len(jobs), "samples")


if __name__ == "__main__":
    main()
