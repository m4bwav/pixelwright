"""A capsule burning through two kinds of air, past heap clouds: the recipe of animate's effects.md as one short program.

Run from the repository root:
    python .github/make_descent.py ../pixelwright.wiki/images/checks
Needs numpy and Pillow. Writes descent.gif into that folder and removes nothing. No pxw.py command draws this; copy the
functions and change them for your ship.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(sys.argv[1] if len(sys.argv) > 1 else "checks")
W, H, FRAMES, ZOOM = 72, 96, 12, 4
AIR = {"nitrogen and oxygen": [(255, 255, 255), (255, 226, 140), (246, 150, 60), (186, 66, 44)],
       "carbon dioxide": [(255, 255, 255), (252, 196, 220), (206, 110, 190), (112, 66, 158)]}
SKY = {"nitrogen and oxygen": [(44, 74, 124), (70, 106, 158), (96, 134, 180), (128, 164, 200), (176, 200, 220)],
       "carbon dioxide": [(104, 62, 52), (134, 84, 64), (160, 106, 78), (184, 132, 98), (210, 166, 130)]}


def capsule():
    """The hull on the picture's own grid, heat shield down: (pixels, colours)."""
    a = np.zeros((H, W, 4), np.uint8)
    for y in range(34, 58):
        half = 5 + (y - 34) * 9 // 23
        a[y, 36 - half:36 + half] = (150, 156, 170, 255)
        a[y, 36 + half // 3:36 + half] = (104, 110, 128, 255)
        a[y, [36 - half, 35 + half]] = (36, 34, 48, 255)
    a[33, 31:41] = a[57, 22:50] = (36, 34, 48, 255)
    a[58, 23:49] = a[59, 26:46] = (86, 60, 54, 255)
    a[42:46, 32:36] = (92, 150, 190, 255)
    return a


def noise(seed, h, w, cell):
    """Smooth noise from 0 to 1 that repeats downwards every h rows, so a scroll of h rows loops."""
    rng = np.random.default_rng(seed)
    ny, nx = h // cell, w // cell + 2
    g = rng.random((ny, nx))
    y, x = np.arange(h) / cell, np.arange(w) / cell
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = (y - y0)[:, None], (x - x0)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    at = lambda j, i: g[np.ix_(j % ny, i)]
    return (at(y0, x0) * (1 - fx) + at(y0, x0 + 1) * fx) * (1 - fy) + (at(y0 + 1, x0) * (1 - fx) + at(y0 + 1, x0 + 1) * fx) * fy


def sheath(hull, step):
    """Strength 0 to 4 per pixel: a shock below the hull, a layer along it, a torn wake above. The wind blows upwards."""
    solid, cols = hull[..., 3] > 0, np.arange(W)
    lead = np.where(solid.any(0), H - 1 - solid[::-1].argmax(0), -99).astype(float)
    # each column takes the lowest hull pixel near it, lifted by a curve, so the shock bends round the edges
    line = (lead[None] - 0.11 * (cols[:, None] - cols[None]) ** 2).max(1) + 4
    torn = np.roll(0.6 * noise(7, H, W, 6) + 0.4 * noise(8, H, W, 3), -step * H // FRAMES, 0)
    yy, xx = np.mgrid[0:H, 0:W]
    centre, half = cols[solid.any(0)].mean(), solid.any(0).sum() / 2
    off = np.abs(xx - centre) / half
    heat = np.zeros((H, W))
    ahead = line[None] - yy                                      # rows behind the shock
    heat = np.where((ahead >= 0) & (off < 1.35), 1.25 - 0.55 * off ** 2 - ahead / 26, 0)
    wake = (yy < 58) & (off < 1.3)
    heat = np.where(wake, (1.15 - (58 - yy) / 62) * (0.35 + 0.9 * torn) * (1.25 - 0.5 * off), heat)
    level = np.digitize(heat, [0.42, 0.56, 0.72, 0.92])          # four drawn steps, no fade
    return np.where(solid, 0, level)


def clouds(step):
    """Shade 0 to 4: heaps of circles bent by two scales of noise, lit from above, standing on a flat base."""
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    yy = (yy + step * H / FRAMES) % H
    wx = xx + 5 * (noise(3, H, W, 12) - 0.5) * 2 + 2 * (noise(4, H, W, 4) - 0.5) * 2
    wy = yy + 4 * (noise(5, H, W, 12) - 0.5) * 2
    shade = np.zeros((H, W), int)
    for bx, by, parts in ((10, 40, ((-9, 5, 7), (0, 9, 10), (9, 5, 6))), (62, 84, ((-10, 5, 7), (-1, 10, 11), (9, 6, 8)))):
        hill = sum(np.exp(-((wx - bx - dx) ** 2 + (wy - by + dy) ** 2) / (r * r * 0.75)) for dx, dy, r in parts)
        inside = (hill > 0.5) & (wy < by)
        shade = np.where(inside, np.clip(1 + (by - wy) / 6, 1, 4).astype(int), shade)
    return shade


def main():
    HERE.mkdir(parents=True, exist_ok=True)
    hull, frames = capsule(), []
    for step in range(FRAMES):
        half = []
        for air in AIR:
            a = np.array(SKY[air], np.uint8)[clouds(step)]
            level = sheath(hull, step)
            a = np.where((level > 0)[..., None], np.array([(0, 0, 0)] + AIR[air][::-1], np.uint8)[level], a)
            half.append(np.where(hull[..., 3:] > 0, hull[..., :3], a).astype(np.uint8))
        both = np.concatenate([half[0], np.zeros((H, 2, 3), np.uint8), half[1]], 1)
        frames.append(Image.fromarray(both).resize((both.shape[1] * ZOOM, H * ZOOM), Image.NEAREST).quantize(32, dither=0))
    frames[0].save(HERE / "descent.gif", save_all=True, append_images=frames[1:], duration=70, loop=0, optimize=True)
    print("descent.gif written to", HERE)


if __name__ == "__main__":
    main()
