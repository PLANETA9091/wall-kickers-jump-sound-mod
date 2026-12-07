#!/usr/bin/env python3
"""Fetch the TikTok sound (music track) for the jump clip.

Primary path: tikwm.com public API (no auth, datacenter-friendly).
Fallback: yt-dlp, if installed. Prints the resolved video id on success.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request

UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"


def fetch_via_tikwm(url: str, out: str) -> str:
    api = f"https://www.tikwm.com/api/?url={url}&hd=1"
    req = urllib.request.Request(api, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    if d.get("code") != 0 or not (d.get("data") or {}).get("music"):
        raise RuntimeError(f"tikwm: code={d.get('code')} msg={d.get('msg')}")
    data = d["data"]
    music = data["music"]
    vid = str(data.get("id") or "")
    req2 = urllib.request.Request(music, headers={"User-Agent": UA, "Referer": "https://www.tikwm.com/"})
    with urllib.request.urlopen(req2, timeout=120) as r, open(out, "wb") as f:
        f.write(r.read())
    if os.path.getsize(out) < 10000:
        raise RuntimeError("tikwm: suspiciously small audio file")
    return vid


def fetch_via_ytdlp(url: str, out: str) -> str:
    base = os.path.splitext(out)[0]
    subprocess.run(
        ["yt-dlp", "-x", "--audio-format", "best", "--no-playlist", "-o", base + ".%(ext)s", url],
        check=True, capture_output=True,
    )
    for ext in (".mp3", ".m4a", ".ogg", ".opus", ".wav", ".webm"):
        if os.path.exists(base + ext):
            os.replace(base + ext, out)
            return "ytdlp"
    raise RuntimeError("yt-dlp produced no audio")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    last_err = None
    for attempt in range(3):
        try:
            vid = fetch_via_tikwm(args.url, args.out)
            print(f"sound fetched via tikwm (video {vid}): {args.out} {os.path.getsize(args.out)} bytes")
            return
        except Exception as e:  # noqa: BLE001
            last_err = e
            print(f"tikwm attempt {attempt + 1} failed: {e}", file=sys.stderr)
    try:
        vid = fetch_via_ytdlp(args.url, args.out)
        print(f"sound fetched via yt-dlp ({vid}): {args.out}")
        return
    except Exception as e:  # noqa: BLE001
        print(f"yt-dlp fallback failed: {e}", file=sys.stderr)
    sys.exit(f"could not fetch sound: {last_err}")


if __name__ == "__main__":
    main()
