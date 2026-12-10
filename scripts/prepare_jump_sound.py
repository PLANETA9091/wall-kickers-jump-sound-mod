#!/usr/bin/env python3
"""Prepare the jump-sound clip(s) from the TikTok audio.

Modes:
  default      - pick the 1 s window with the highest RMS (loudness), apply
                 short fades, normalize, save WAV + OGG masters.
  --full       - keep the WHOLE audio (no cutting), only normalize and fade.
  --random-sec - generate COUNT random windows of this length as
                 clip_0000.wav .. clip_NNNN.wav for per-sample injection
                 (every jump plays a different random part of the track).
"""
import argparse
import os
import subprocess
import wave

import numpy as np

TARGET_SEC = 1.0
FADE_SEC = 0.008
SR = 44100


def finish_clip(clip: np.ndarray) -> np.ndarray:
    """Short fades on both ends + peak-normalize to 0.85."""
    fade = int(SR * FADE_SEC)
    fade = min(fade, len(clip) // 2)
    clip[:fade] *= np.linspace(0, 1, fade)
    clip[-fade:] *= np.linspace(1, 0, fade)
    peak = float(np.max(np.abs(clip)))
    if peak > 0:
        clip = clip * (0.85 / peak)
    return np.clip(clip, -1.0, 1.0)


def write_wav(path: str, clip: np.ndarray, sr: int) -> None:
    st = np.stack([clip, clip], axis=1)
    st16 = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(st16.tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="source audio (any format ffmpeg reads)")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--full", action="store_true",
                    help="use the whole audio instead of the loudest 1 s window")
    ap.add_argument("--random-sec", type=float, default=0.0,
                    help="generate COUNT random windows of this many seconds each")
    ap.add_argument("--count", type=int, default=143,
                    help="number of random clips (with --random-sec)")
    ap.add_argument("--seed", type=int, default=None,
                    help="RNG seed for reproducible builds")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    raw_wav = os.path.join(args.outdir, "clip.wav")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", args.src,
         "-ac", "2", "-ar", str(SR), "-f", "wav", raw_wav],
        check=True,
    )
    with wave.open(raw_wav, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1, 2)
    mono = data.astype(np.float32).mean(axis=1) / 32768.0

    if args.random_sec > 0:
        rng = np.random.default_rng(args.seed)
        win = int(sr * args.random_sec)
        hi = max(1, len(mono) - win)
        starts = rng.uniform(0, hi, size=args.count).astype(int)
        for i, t0 in enumerate(starts):
            seg = finish_clip(mono[t0 : t0 + win].copy())
            write_wav(os.path.join(args.outdir, f"clip_{i:04d}.wav"), seg, sr)
        print(
            f"src_duration={len(mono)/sr:.2f}s random mode: {args.count} clips "
            f"x {args.random_sec}s seed={args.seed} (start 0..{hi/sr:.2f}s)"
        )
        return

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

    clip = finish_clip(clip)
    write_wav(raw_wav, clip, sr)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", raw_wav,
         "-c:a", "libvorbis", "-q:a", "6", os.path.join(args.outdir, "clip.ogg")],
        check=True,
    )
    mode = "full" if args.full else f"best_window={best_t/sr:.2f}s"
    print(
        f"src_duration={len(mono)/sr:.2f}s mode={mode} "
        f"clip_duration={len(clip)/sr:.2f}s peak_after={float(np.max(np.abs(clip))):.3f}"
    )
    print(f"wrote {raw_wav} and {os.path.join(args.outdir, 'clip.ogg')} "
          f"({len(clip)/sr:.2f} s, {sr} Hz, stereo)")


if __name__ == "__main__":
    main()
