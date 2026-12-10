#!/usr/bin/env python3
"""CS:GO weapon rarity icons into themeSelect.ptex (the Win A Prize wheel icons).
6 theme icons -> weapon tiles with rarity colors; shuffle icon kept untouched."""
import gzip
import os
import struct

import numpy as np
from PIL import Image, ImageDraw

TD = "work/wk/build/decode/assets/Media/Texture Groups/"
OUT = "work/csgo_assets/assets/Media/Texture Groups/"

OUTLINE = (18, 20, 24, 255)
BG_TOP = (56, 63, 74, 255)
BG_BOT = (29, 34, 42, 255)
SIL = (18, 20, 24, 255)
SIL_HI = (107, 118, 128, 255)

# theme icon bands (from alpha components), atlas 608x272
ICONS = [
    (182, 2, 313, 133, "AK-47", (235, 75, 75)),      # covert red
    (318, 7, 454, 133, "AWP", (211, 44, 230)),       # classified pink
    (459, 7, 595, 133, "M4A4", (75, 105, 255)),      # mil-spec blue
    (182, 138, 323, 269, "Deagle", (136, 71, 255)),  # restricted purple
    (328, 138, 469, 269, "Karambit", (255, 215, 0)), # rare special gold
    (474, 143, 605, 269, "Nova", (94, 152, 217)),    # industrial blue
]


def lerp(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def weapon_rects(name):
    """chunky side-view silhouettes in a 104x64 box (x,y,w,h)"""
    if name == "AK-47":
        return [(62, 22, 38, 6), (90, 14, 4, 8), (55, 18, 22, 4),
                (30, 20, 33, 12), (8, 26, 24, 10), (4, 33, 11, 8),
                (34, 32, 8, 14), (44, 32, 10, 8), (42, 40, 11, 8)]
    if name == "AWP":
        return [(55, 24, 45, 5), (95, 22, 6, 9), (25, 22, 34, 10),
                (38, 12, 24, 7), (44, 19, 4, 3), (55, 19, 4, 3),
                (6, 24, 21, 12), (10, 19, 13, 5), (28, 32, 8, 12),
                (44, 32, 10, 8)]
    if name == "M4A4":
        return [(66, 24, 32, 5), (86, 16, 4, 8), (36, 13, 28, 7),
                (30, 20, 37, 11), (10, 22, 21, 10), (16, 26, 15, 6),
                (34, 31, 8, 12), (48, 31, 9, 8), (47, 38, 9, 6)]
    if name == "Deagle":
        return [(30, 18, 42, 10), (30, 22, 7, 8), (58, 28, 12, 20),
                (50, 30, 10, 3), (70, 26, 5, 5)]
    if name == "Karambit":
        return [(34, 22, 22, 6), (46, 26, 17, 7), (55, 31, 11, 7),
                (61, 37, 7, 7), (20, 20, 17, 9)]
    if name == "Nova":
        return [(50, 22, 44, 6), (54, 28, 17, 7), (30, 20, 23, 12),
                (8, 24, 23, 10), (44, 32, 7, 4)]
    return []


def draw_tile(hw, hh, name, rarity):
    im = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([2, 2, hw - 3, hh - 3], radius=9, fill=OUTLINE)
    # background gradient
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([4, 4, hw - 5, hh - 5], radius=8, fill=255)
    grad = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(4, hh - 5):
        t = (y - 4) / max(1, hh - 9)
        gd.line([(4, y), (hw - 5, y)], fill=lerp(BG_TOP, BG_BOT, t))
    im.paste(grad, (0, 0), mask)
    # rarity bar + glow above it
    by0 = hh - int(hh * 0.24)
    dr.rectangle([4, by0, hw - 5, hh - 5], fill=lerp(rarity, (0, 0, 0), 0.35) + (255,))
    dr.rectangle([4, by0, hw - 5, by0 + 3], fill=rarity + (255,))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(glow)
    for i, a in enumerate((28, 20, 12, 6)):
        gd2.rectangle([4, by0 - 4 - i, hw - 5, by0 - 4 - i], fill=rarity + (a,))
    im.paste(glow, (0, 0), mask)
    # weapon silhouette (scaled into upper area)
    rects = weapon_rects(name)
    sc = Image.new("RGBA", (104, 64), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sc)
    for x, y, w, h in rects:
        sd.rectangle([x, y, x + w - 1, y + h - 1], fill=SIL)
        sd.line([(x, y), (x + w - 1, y)], fill=SIL_HI)
    karambit_ring = name == "Karambit"
    if karambit_ring:
        sd.ellipse([8, 18, 20, 30], outline=SIL, width=4)
    tw, th = int(hw * 0.72), int(hh * 0.44)
    sc = sc.resize((tw, th), Image.NEAREST)
    im.paste(sc, ((hw - tw) // 2, int(hh * 0.14)), sc)
    # sheen
    dr.line([(8, 6), (hw - 9, 6)], fill=(110, 121, 131, 255))
    return im


def main():
    d = gzip.decompress(open(TD + "themeSelect.ptex", "rb").read())
    w = struct.unpack_from("<I", d, 0x34)[0]
    h = struct.unpack_from("<I", d, 0x38)[0]
    arr = np.frombuffer(d[80:80 + w * h * 4], dtype=np.uint8).reshape(h, w, 4).copy()
    for x0, y0, x1, y1, name, rarity in ICONS:
        bw, bh = x1 - x0 + 1, y1 - y0 + 1
        tile = draw_tile(bw // 2, bh // 2, name, rarity).resize((bw, bh), Image.NEAREST)
        arr[y0:y1 + 1, x0:x1 + 1, :] = np.asarray(tile)
        print(f"{name}: tile {bw}x{bh} at [{x0},{y0}]")
    blob = gzip.compress(d[:80] + arr.tobytes(), 9)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT + "themeSelect.ptex", "wb").write(blob)
    print("wrote", OUT + "themeSelect.ptex", len(blob), "B")

    # preview
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            bg[y:y + 16, x:x + 16] = 70 if ((x // 16 + y // 16) % 2) else 50
    a = arr[:, :, 3:4].astype(np.float32) / 255.0
    comp = (arr[:, :, :3].astype(np.float32) * a + bg * (1 - a)).astype(np.uint8)
    Image.fromarray(comp).save("work/tex/preview_themeselect.png")
    print("preview saved")


if __name__ == "__main__":
    main()
