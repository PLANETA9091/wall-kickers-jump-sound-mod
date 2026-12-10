#!/usr/bin/env python3
"""Draw CS:GO-style weapon cases into the winaprize/freegift atlases. v2

Sprites (bands confirmed from panims UV quads + row profile):
  winaprize.ptex 266x582: tray  y[0..156]   (open bottom half of the ball)
                          lid   y[163..323] (top half, flies off)
                          case  y[325..581] (closed ball)
  freegift.ptex 254x518:  open  y[0..246]
                          closed y[247..517]
Design v2: lid/tray are rectangular halves of the case (coherent split),
dark interiors with amber glow, chunky pixels (half-res, nearest x2).
"""
import gzip
import os
import struct

import numpy as np
from PIL import Image, ImageDraw

TD = "work/wk/build/decode/assets/Media/Texture Groups/"
OUT = "work/csgo_assets/assets/Media/Texture Groups/"

OUTLINE = (20, 22, 26, 255)
BODY_TOP = (78, 88, 98, 255)
BODY_MID = (58, 66, 75, 255)
BODY_BOT = (34, 38, 43, 255)
RIM = (86, 96, 106, 255)
SHEEN = (110, 121, 131, 255)
GOLD = (222, 160, 54, 255)
GOLD_HI = (242, 194, 94, 255)
GOLD_DK = (150, 105, 25, 255)
GLOW = (255, 207, 110, 255)
GLOW_MID = (170, 112, 34, 255)
DARK_IN = (23, 26, 31, 255)
LATCH = (42, 47, 52, 255)


def lerp(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def grad_rows(dr, x0, y0, x1, y1, c_top, c_mid, c_bot):
    h = y1 - y0
    for y in range(y0, y1):
        t = (y - y0) / max(1, h - 1)
        c = lerp(c_top, c_mid, t / 0.45) if t < 0.45 else lerp(c_mid, c_bot, (t - 0.45) / 0.55)
        dr.line([(x0, y), (x1 - 1, y)], fill=c)


def body_gradient(img, box, radius):
    """gradient fill clipped to rounded rect box=(x0,y0,x1,y1)"""
    x0, y0, x1, y1 = box
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=radius, fill=255)
    grad = Image.new("RGBA", img.size, (0, 0, 0, 0))
    grad_rows(ImageDraw.Draw(grad), x0, y0, x1, y1, BODY_TOP, BODY_MID, BODY_BOT)
    img.paste(grad, (0, 0), mask)


def draw_case(dr, x0, y0, x1, y1, stripe_t=0.40, stripe_b=0.58, latch=True):
    """closed weapon case, front view (half-res coords)"""
    dr.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=10, fill=OUTLINE)
    body_gradient(dr._image, (x0 + 2, y0 + 2, x1 - 3, y1 - 3), 8)
    sy0 = y0 + int((y1 - y0) * stripe_t)
    sy1 = y0 + int((y1 - y0) * stripe_b)
    dr.rectangle([x0 + 2, sy0, x1 - 3, sy1 - 1], fill=GOLD_DK)
    dr.rectangle([x0 + 3, sy0 + 1, x1 - 4, sy1 - 2], fill=GOLD)
    dr.line([(x0 + 3, sy0 + 1), (x1 - 4, sy0 + 1)], fill=GOLD_HI)
    dr.line([(x0 + 3, sy1 - 2), (x1 - 4, sy1 - 2)], fill=GOLD_DK)
    if latch:
        cx = (x0 + x1) // 2
        lw = max(16, (x1 - x0) // 6)
        dr.rounded_rectangle([cx - lw // 2 - 1, y0 - 2, cx + lw // 2 + 1, y0 + 12], radius=3, fill=OUTLINE)
        dr.rounded_rectangle([cx - lw // 2, y0 - 1, cx + lw // 2, y0 + 10], radius=3, fill=LATCH)
        dr.rectangle([cx - 2, y0 + 3, cx + 1, y0 + 6], fill=GOLD)
    dr.line([(x0 + 6, y0 + 3), (x1 - 7, y0 + 3)], fill=SHEEN)
    for rx, ry in ((x0 + 7, y0 + 7), (x1 - 9, y0 + 7), (x0 + 7, y1 - 9), (x1 - 9, y1 - 9)):
        dr.rectangle([rx, ry, rx + 1, ry + 1], fill=RIM)


def draw_lid(dr, x0, y0, x1, y1):
    """case top half: rounded top corners, flat bottom, dark underside strip"""
    r = 9
    dr.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=r, fill=OUTLINE)
    dr.rectangle([x0, y1 - r - 1, x1, y1 - 1], fill=OUTLINE)  # square bottom corners
    body_gradient(dr._image, (x0 + 2, y0 + 2, x1 - 3, y1 - 3), 7)
    dr.rectangle([x0 + 2, y1 - r - 3, x1 - 3, y1 - 3], fill=BODY_BOT)
    # underside (interior, seen when lifted)
    dr.rectangle([x0 + 2, y1 - 8, x1 - 3, y1 - 3], fill=DARK_IN)
    dr.line([(x0 + 2, y1 - 8), (x1 - 3, y1 - 8)], fill=RIM)
    # gold stripe
    sy0 = y0 + int((y1 - y0) * 0.34)
    sy1 = y0 + int((y1 - y0) * 0.54)
    dr.rectangle([x0 + 2, sy0, x1 - 3, sy1 - 1], fill=GOLD_DK)
    dr.rectangle([x0 + 3, sy0 + 1, x1 - 4, sy1 - 2], fill=GOLD)
    dr.line([(x0 + 3, sy0 + 1), (x1 - 4, sy0 + 1)], fill=GOLD_HI)
    dr.line([(x0 + 3, sy1 - 2), (x1 - 4, sy1 - 2)], fill=GOLD_DK)
    dr.line([(x0 + 6, y0 + 3), (x1 - 7, y0 + 3)], fill=SHEEN)


def draw_tray(dr, x0, y0, x1, y1):
    """case bottom half: metal rim on top, dark interior, amber glow bottom"""
    r = 9
    dr.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=r, fill=OUTLINE)
    dr.rectangle([x0, y0, x1, y0 + r + 1], fill=OUTLINE)  # square top corners
    # interior
    dr.rectangle([x0 + 2, y0 + 2, x1 - 3, y1 - 3], fill=DARK_IN)
    # metal rim band
    dr.rectangle([x0 + 2, y0 + 2, x1 - 3, y0 + 7], fill=BODY_MID)
    dr.line([(x0 + 2, y0 + 2), (x1 - 3, y0 + 2)], fill=SHEEN)
    dr.line([(x0 + 2, y0 + 7), (x1 - 3, y0 + 7)], fill=(30, 34, 39, 255))
    # glow near bottom, clipped to interior
    img = dr._image
    clip = Image.new("L", img.size, 0)
    ImageDraw.Draw(clip).rectangle([x0 + 4, y0 + 8, x1 - 5, y1 - 4], fill=255)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gy0 = y0 + int((y1 - y0) * 0.42)
    for y in range(gy0, y1 - 3):
        t = (y - gy0) / max(1, y1 - 3 - gy0)
        c = lerp(GLOW_MID, GLOW, t)
        gd.line([(x0 + 4, y), (x1 - 5, y)], fill=c)
    # fade glow top edge
    fade = Image.new("L", img.size, 0)
    fd = ImageDraw.Draw(fade)
    for y in range(gy0, min(gy0 + 14, y1)):
        fd.line([(x0, y), (x1, y)], fill=int(255 * (y - gy0) / 14))
    gd.rectangle([x0, gy0 + 14, x1, y1], fill=(255, 255, 255, 255))
    img.paste(glow, (0, 0), Image.composite(clip, Image.new("L", img.size, 0), fade))
    # prize silhouette hint inside glow (dark rounded shape)
    dr.rounded_rectangle([(x0 + x1) // 2 - 14, y1 - int((y1 - y0) * 0.30),
                          (x0 + x1) // 2 + 14, y1 - 6], radius=4, fill=(40, 30, 12, 255))
    dr.rounded_rectangle([(x0 + x1) // 2 - 12, y1 - int((y1 - y0) * 0.30) + 2,
                          (x0 + x1) // 2 + 12, y1 - 8], radius=3, fill=(90, 62, 18, 255))


def draw_open_gift(dr, x0, y0, x1, y1):
    """open case: lid raised behind + glowing tray in front"""
    mid = y0 + int((y1 - y0) * 0.50)
    draw_lid(dr, x0 + 7, y0 + 2, x1 - 7, mid - 4)
    draw_tray(dr, x0, mid + 2, x1, y1 - 2)


def sprite_img(w, h, painter, scale=2):
    hw, hh = max(1, w // scale), max(1, h // scale)
    im = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    painter(dr, 0, 0, hw, hh)
    return im.resize((w, h), Image.NEAREST)


def load_atlas(name):
    d = gzip.decompress(open(TD + name + ".ptex", "rb").read())
    w = struct.unpack_from("<I", d, 0x34)[0]
    h = struct.unpack_from("<I", d, 0x38)[0]
    return d[:80], np.frombuffer(d[80:80 + w * h * 4], dtype=np.uint8).reshape(h, w, 4).copy()


def save_atlas(hdr, arr, outname):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data = hdr + arr.tobytes()
    blob = gzip.compress(data, 9)
    open(OUT + outname, "wb").write(blob)
    print(f"wrote {OUT + outname} ({len(blob)} B)")


def preview(arr, path):
    h, w = arr.shape[:2]
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            bg[y:y + 16, x:x + 16] = 70 if ((x // 16 + y // 16) % 2) else 50
    a = arr[:, :, 3:4].astype(np.float32) / 255.0
    comp = (arr[:, :, :3].astype(np.float32) * a + bg * (1 - a)).astype(np.uint8)
    Image.fromarray(comp).save(path)
    print("preview:", path)


def main():
    hdr, arr = load_atlas("winaprize")
    H, W = arr.shape[:2]
    arr[:, :, :] = 0
    arr[0:157, :, :] = sprite_img(W, 157, draw_tray)
    arr[163:324, :, :] = sprite_img(W, 161, draw_lid)
    arr[325:582, :, :] = sprite_img(W, 257, lambda d, x0, y0, x1, y1: draw_case(d, 14, 6, W - 14, 251))
    save_atlas(hdr, arr, "winaprize.ptex")
    preview(arr, "work/tex/preview_winaprize.png")

    hdr2, arr2 = load_atlas("freegift")
    W2 = arr2.shape[1]
    arr2[:, :, :] = 0
    arr2[0:247, :, :] = sprite_img(W2, 247, draw_open_gift)
    arr2[247:518, :, :] = sprite_img(W2, 271, lambda d, x0, y0, x1, y1: draw_case(d, 10, 6, W2 - 10, 265))
    save_atlas(hdr2, arr2, "freegift.ptex")
    preview(arr2, "work/tex/preview_freegift.png")


if __name__ == "__main__":
    main()
