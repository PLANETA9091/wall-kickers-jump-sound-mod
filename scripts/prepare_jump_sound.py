#!/usr/bin/env python3
"""Prepare the jump-sound clip from the TikTok audio.

Default: picks the 1 s window with the highest RMS (loudness), applies short
fades, normalizes and saves WAV + OGG masters for later injection.
With --full: keeps the WHOLE audio (no cutting), only normalizes and fades.
"""
import argparse
import os
import subprocess
import wave

import numpy as np

TARGET_SEC = 1.0
FADE_SEC = 0.008
SR = 44100


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="source audio (any format ffmpeg reads)")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--full", action="store_true",
                    help="use the whole audio instead of the loudest 1 s window")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    out_wav = os.path.join(args.outdir, "clip.wav")
    out_ogg = os.path.join(args.outdir, "clip.ogg")

    # decode source to raw stereo s16 @44100 via ffmpeg
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", args.src,
         "-ac", "2", "-ar", str(SR), "-f", "wav", out_wav],
        check=True,
    )

    with wave.open(out_wav, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1, 2)

    mono = data.astype(np.float32).mean(axis=1) / 32768.0
    if args.full:
        best_t = 0
        clip = mono.copy()
        # trim trailing silence so the file does not pad with nothing
        loud = np.where(np.abs(clip) > 1e-4)[0]
        if len(loud):
            clip = clip[: loud[-1] + int(sr * 0.05)]
    else:
        win = int(sr * TARGET_SEC)
        step = int(sr * 0.25)
        best_t, best_rms = 0, -1.0
        for t0 in range(0, max(1, len(mono) - win), step):
            rms = float(np.sqrt(np.mean(mono[t0 : t0 + win] ** 2)))
            if rms > best_rms:
                best_rms, best_t = rms, t0
        clip = mono[best_t : best_t + win].copy()
    fade = int(sr * FADE_SEC)
    clip[:fade] *= np.linspace(0, 1, fade)
    clip[-fade:] *= np.linspace(1, 0, fade)
    peak = float(np.max(np.abs(clip)))
    if peak > 0:
        clip = clip * (0.85 / peak)
    clip = np.clip(clip, -1.0, 1.0)
    st = np.stack([clip, clip], axis=1)
    st16 = (st * 32767).astype(np.int16)

    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(st16.tobytes())

    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", out_wav,
         "-c:a", "libvorbis", "-q:a", "6", out_ogg],
        check=True,
    )
    mode = "full" if args.full else f"best_window={best_t/sr:.2f}s"
    print(
        f"src_duration={len(mono)/sr:.2f}s mode={mode} "
        f"clip_duration={len(clip)/sr:.2f}s peak_after={float(np.max(np.abs(clip))):.3f}"
    )
    print(f"wrote {out_wav} and {out_ogg} ({len(clip)/sr:.2f} s, {sr} Hz, stereo)")


if __name__ == "__main__":
    main()
