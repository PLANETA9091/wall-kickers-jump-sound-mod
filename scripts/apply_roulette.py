#!/usr/bin/env python3
"""Inject the CS:GO case-opening roulette overlay into a decoded Wall Kickers tree.

Usage:  python3 scripts/apply_roulette.py <decoded-apk-dir>

1. Copies smali/com/wkmod/roulette/RouletteView.smali into smali_classes2/.
2. Adds the attach() hook to KumoAppActivity.onWindowFocusChanged (AFTER the
   content view exists, so the overlay lands on top of the game view).
   The anchor (setImmersiveMode call) appears 3x in the class - we only patch
   inside the onWindowFocusChanged method block.

RouletteView implements everything: an "OPEN CASE" button pinned bottom-right
of the decor view, a fullscreen overlay with a horizontal item strip that
eases out over ~6 s, mechanical ticks (catalog spin%1..13 samples) on every
tile crossing, and a gold reveal of the winning tile with the case-open sound.
"""
import os
import shutil
import sys

HOOK = "    invoke-static {p0}, Lcom/wkmod/roulette/RouletteView;->attach(Landroid/app/Activity;)V\n"
ANCHOR = "    invoke-static {p0}, Lcom/kumobius/android/Utils;->setImmersiveMode(Landroid/app/Activity;)V\n"
METHOD = ".method public onWindowFocusChanged(Z)V"
ACTIVITY = "smali_classes2/com/kumobius/android/KumoAppActivity.smali"


def fail(msg):
    print("apply_roulette ERROR:", msg)
    sys.exit(1)


def main():
    decode = sys.argv[1] if len(sys.argv) > 1 else "work/wk/build_csgo/decode_full"
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    src = os.path.join(repo, "smali", "com", "wkmod", "roulette", "RouletteView.smali")
    if not os.path.exists(src):
        fail(f"smali source missing: {src}")
    dst_dir = os.path.join(decode, "smali_classes2", "com", "wkmod", "roulette")
    os.makedirs(dst_dir, exist_ok=True)
    shutil.copy(src, dst_dir)
    print(f"copied RouletteView.smali -> {dst_dir}")

    act = os.path.join(decode, ACTIVITY)
    if not os.path.exists(act):
        fail(f"activity smali missing: {act}")
    code = open(act, encoding="utf-8").read()

    start = code.find(METHOD)
    if start < 0:
        fail("onWindowFocusChanged method not found in KumoAppActivity")
    end = code.find(".end method", start)
    if end < 0:
        fail("onWindowFocusChanged block unterminated")
    block = code[start:end]

    if "RouletteView;->attach" in block:
        print("hook already present")
        return

    if block.count(ANCHOR) != 1:
        fail(f"setImmersiveMode anchor count in onWindowFocusChanged = {block.count(ANCHOR)}, expected 1")

    patched = block.replace(ANCHOR, ANCHOR + "\n" + HOOK, 1)
    open(act, "w", encoding="utf-8").write(code[:start] + patched + code[end:])
    print("hook injected into KumoAppActivity.onWindowFocusChanged")


if __name__ == "__main__":
    main()
