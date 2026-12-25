"""Draws the pictures and prints the outputs of three wiki recipes: ground tiles, an item sheet, checking views.

Run: python 2026-12-24-wiki-verify-recipes.py <extracted release> <new scratch folder>
The release is `git archive vX.Y.Z | tar -x`, never a working tree. Fixtures are drawn here in code; the pictures for
the wiki's images/recipes land in <scratch>/wiki.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

pxw = Path(sys.argv[1]).resolve() / "skills/pixelwright/scripts/pxw.py"
work = Path(sys.argv[2])
work.mkdir(parents=True)
os.chdir(work)
Path("wiki").mkdir()
INK = (24, 20, 37, 255)


def run(*args):
    r = subprocess.run([sys.executable, str(pxw), *args], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    print("##", "pxw.py", *args, "-> exit", r.returncode)
    print(r.stdout.strip() or r.stderr.strip())
    return json.loads(r.stdout)


def big(src, name, z, on=None):
    im = Image.open(src).convert("RGBA")
    if on:
        g = Image.new("RGBA", im.size, on)
        g.alpha_composite(im)
        im = g
    im.resize((im.width * z, im.height * z), Image.NEAREST).save(f"wiki/{name}.png")


# a grass tile: flat green, tufts and one flower, wrapping by construction
rng = np.random.default_rng(4)
g = np.zeros((32, 32, 4), np.uint8)
g[:] = (92, 150, 62, 255)
for _ in range(150):
    y, x = rng.integers(0, 32, 2)
    c = [(70, 124, 54, 255), (116, 172, 74, 255)][int(rng.integers(2))]
    for dy, dx in ((0, 0), (1, 0), (0, 1), (-1, 2)):
        g[(y + dy) % 32, (x + dx) % 32] = c
flower = g.copy()
for dy, dx in ((0, 0), (0, 2), (2, 0), (2, 2), (-1, 1), (3, 1), (1, -1), (1, 3)):
    flower[14 + dy, 14 + dx] = (240, 236, 220, 255)
flower[14:17, 14:17][1, 1] = (236, 190, 60, 255)
Image.fromarray(g).save("grass.png")
Image.fromarray(flower).save("flower.png")
run("tilecheck", "grass.png")
run("tilevary", "grass.png", "family", "--count", "4")
run("tilelay", "map", "grass.png", *sorted(p.as_posix() for p in Path("family").glob("*.png")), "--feature", "flower.png")
big("map/preview.png", "tilelay-preview", 1)


def shape(rows, colours):
    a = np.zeros((len(rows), len(rows[0]), 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                a[y, x] = INK if ch == "#" else (*colours[ch], 255)
    return a


THINGS = [
    shape(["...####...", "...#cc#...", "...####...", "...#gg#...", "..#gggg#..", ".#rrrrrr#.", "#rwrrrrrr#", "#rwrrrrrr#",
           "#rrrrrrrr#", ".#rrrrrr#.", "..######.."], dict(c=(170, 112, 62), g=(190, 220, 235), r=(214, 52, 64), w=(250, 170, 176))),
    shape(["..#######..", ".#yyyyyyy#.", "#yywwyyyyy#", "#yy#####yy#", "#y#.....#y#", "#y#.....#y#", "#y#.....#o#",
           "#yy#####oo#", "#yyyyyyooo#", ".#yyyoooo#.", "..#######.."], dict(y=(240, 196, 60), w=(255, 240, 180), o=(198, 134, 40))),
    shape(["#############", "#lllllllllll#", "#wrrrrrrrrrw#", ".#wrr#rr#rw#.", "..#wrrrrrw#..", "...#wr#rw#...", "....#www#....",
           ".....###....."], dict(l=(236, 92, 84), r=(222, 60, 62), w=(214, 238, 196))),
    shape([".....###", "....#ss#", "...#sws#", "..#sws#.", ".#sws#..", "##ws#...", "#b##....", "#bb#....", ".##....."],
          dict(s=(150, 164, 186), w=(236, 242, 250), b=(140, 84, 44))),
    shape(["y.....", ".y..y.", "......", "..##..", ".#oo#.", "#oyyo#", ".#oo#.", "..##..", "..bb..", "..bb..", "..bb..",
           "..bb..", "..bb.."], dict(y=(255, 226, 90), o=(238, 120, 40), b=(120, 74, 42))),
    shape(["##########", "#tttttttt#", "#t#wwww#t#", "#twwwwwwt#", "#twkwwkwt#", "#twwwwwwt#", "#tt#kk#tt#", "#tttttttt#",
           "##########"], dict(t=(46, 104, 168), w=(238, 232, 214), k=(24, 20, 37)))]
OFF = [(0, 0), (0, 1), (4, -1), (-4, 2), (1, 6), (0, -1)]  # rows that no straight line separates
sheet = np.zeros((36, 54, 4), np.uint8)
sheet[:] = (104, 202, 106, 255)
for i, (t, (dy, dx)) in enumerate(zip(THINGS, OFF)):
    h, w = t.shape[:2]
    y, x = i // 3 * 18 + (18 - h) // 2 + dy, i % 3 * 18 + (18 - w) // 2 + dx
    part = sheet[y:y + h, x:x + w]
    part[t[..., 3] > 0] = t[t[..., 3] > 0]
Image.fromarray(sheet.repeat(10, 0).repeat(10, 1)).save("sheet.png")
res = run("items", "sheet.png", "icons", "--sheet", "2x3", "--names", "potion,ring,melon,sword,torch,crate")
for n, t in zip(("potion", "ring", "melon", "sword", "torch", "crate"), THINGS):
    a = np.array(Image.open(f"icons/{n}.png"))
    print(n, "pixels as drawn:", int((a[..., 3] > 0).sum()) == int((t[..., 3] > 0).sum()))
big("sheet.png", "items-sheet", 1)
big("icons/_sheet.png", "items-icons", 10, (58, 62, 78, 255))

# a gem cut out of a white page, its edge still half white
yy, xx = np.mgrid[0:32, 0:32]
d = np.hypot(yy - 15.5, xx - 15.5)
gem = np.zeros((32, 32, 4), np.uint8)
for r, c in ((13, (150, 40, 60)), (10, (190, 60, 80)), (5, (225, 110, 120))):
    gem[d <= r] = [*c, 255]
edge = (d <= 13) & ~(np.roll(d <= 13, 1, 0) & np.roll(d <= 13, -1, 0) & np.roll(d <= 13, 1, 1) & np.roll(d <= 13, -1, 1))
gem[edge, :3] = (202, 146, 156)
Image.fromarray(gem).save("gem.png")
run("halo", "gem.png", "--view", "halo.png", "--fix", "gem-clean.png")
big("halo.png", "halo-view", 1)

# a lamp of four frames: the flame moves, and one pixel of the stand flickers by accident
strip = np.zeros((24, 96, 4), np.uint8)
for i in range(4):
    f = strip[:, 24 * i:24 * i + 24]
    f[8:22, 11:13] = (96, 70, 52, 255)
    f[21:23, 8:16] = (70, 52, 44, 255)
    f[3 + i % 2:8, 10:14] = (244, 170, 50, 255)
    f[5:7, 11:13] = (255, 232, 140, 255)
strip[15, 24 * 2 + 11] = (140, 100, 70, 255)
Image.fromarray(strip).save("lamp.png")
run("motion", "lamp.png", "heat.png", "--still", "8,8,16,24")
big("heat.png", "motion-heat", 1)
