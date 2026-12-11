#!/usr/bin/env python3
"""Find sprite bounding boxes in the decoded atlases via alpha components."""
import gzip
import struct
import sys

import numpy as np

TD = "work/wk/build/decode/assets/Media/Texture Groups/"


def load(name):
    d = gzip.decompress(open(TD + name + ".ptex", "rb").read())
    w = struct.unpack_from("<I", d, 0x34)[0]
    h = struct.unpack_from("<I", d, 0x38)[0]
    a = np.frombuffer(d[80:80 + w * h * 4], dtype=np.uint8).reshape(h, w, 4)
    return a


def components(alpha):
    """label connected components of alpha>16 (4-connectivity), pure numpy-ish BFS"""
    mask = alpha > 16
    lab = np.zeros(mask.shape, dtype=np.int32)
    cur = 0
    boxes = []
    H, W = mask.shape
    for sy in range(H):
        for sx in range(W):
            if mask[sy, sx] and lab[sy, sx] == 0:
                cur += 1
                stack = [(sy, sx)]
                lab[sy, sx] = cur
                y0, y1, x0, x1, n = sy, sy, sx, sx, 0
                while stack:
                    y, x = stack.pop()
                    n += 1
                    y0 = min(y0, y); y1 = max(y1, y)
                    x0 = min(x0, x); x1 = max(x1, x)
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and lab[yy, xx] == 0:
                            lab[yy, xx] = cur
                            stack.append((yy, xx))
                boxes.append((n, x0, y0, x1, y1))
    return sorted(boxes, reverse=True)


def main():
    for name in ("winaprize", "freegift"):
        a = load(name)
        print(f"== {name} {a.shape[1]}x{a.shape[0]}")
        for n, x0, y0, x1, y1 in components(a[:, :, 3]):
            if n < 50:
                continue
            print(f"  component: {n:7d} px  bbox x[{x0}..{x1}] y[{y0}..{y1}] "
                  f"size {x1-x0+1}x{y1-y0+1}")


if __name__ == "__main__":
    sys.exit(main())
