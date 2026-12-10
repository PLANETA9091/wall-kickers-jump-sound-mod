#!/usr/bin/env python3
"""Inject the CS:GO case-opening roulette overlay into a decoded Wall Kickers tree.

Usage:  python3 scripts/apply_roulette.py <decoded-apk-dir>

1. Copies smali/com/wkmod/roulette/RouletteView.smali into smali_classes2/.
2. Adds the attach() hook after super.onCreate() in KumoAppActivity.

RouletteView implements everything: an "OPEN CASE" button pinned bottom-right
of the decor view, a fullscreen overlay with a horizontal item strip that
eases out over ~6 s, mechanical ticks (catalog spin%1..13 samples) on every
tile crossing, and a gold reveal of the winning tile with the case-open sound.
"""
import os
import shutil
import sys

HOOK = "    invoke-static {p0}, Lcom/wkmod/roulette/RouletteView;->attach(Landroid/app/Activity;)V\n"
ACTIVITY = "smali_classes2/com/kumobius/android/KumoAppActivity.smali"
SUPER_LINE = "    invoke-super {p0, p1}, Landroidx/appcompat/app/AppCompatActivity;->onCreate(Landroid/os/Bundle;)V\n"


def main():
    decode = sys.argv[1] if len(sys.argv) > 1 else "work/wk/build_csgo/decode_full"
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    src = os.path.join(repo, "smali", "com", "wkmod", "roulette", "RouletteView.smali")
    dst_dir = os.path.join(decode, "smali_classes2", "com", "wkmod", "roulette")
    os.makedirs(dst_dir, exist_ok=True)
    shutil.copy(src, dst_dir)
    print(f"copied RouletteView.smali -> {dst_dir}")

    act = os.path.join(decode, ACTIVITY)
    code = open(act, encoding="utf-8").read()
    if "RouletteView;->attach" in code:
        print("hook already present")
    elif SUPER_LINE in code:
        code = code.replace(SUPER_LINE, SUPER_LINE + "\n" + HOOK, 1)
        open(act, "w", encoding="utf-8").write(code)
        print("hook injected into KumoAppActivity.onCreate")
    else:
        raise SystemExit("super.onCreate anchor not found - inspect manually")


if __name__ == "__main__":
    main()
