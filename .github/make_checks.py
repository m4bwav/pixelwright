"""Draw the pictures of the wiki's "Checks and repairs" page: every input is drawn here in code and run through pxw.py.

Run from the repository root:
    python .github/make_checks.py ../pixelwright.wiki/images/checks
Needs numpy, Pillow and, for debris, SciPy. Writes its own PNG files into that folder and removes nothing. Each command
and its JSON answer go to stdout, which is where the page's numbers come from.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(sys.argv[1] if len(sys.argv) > 1 else "checks").resolve()
PXW = Path(__file__).resolve().parents[1] / "skills" / "pixelwright" / "scripts" / "pxw.py"
PAPER, NIGHT = (236, 232, 224, 255), (28, 28, 36, 255)
INK, SKIN, HAIR = (34, 28, 44, 255), (236, 188, 148, 255), (120, 66, 40, 255)
COAT, COATSH, TROUSER, SHOE = (64, 112, 176, 255), (44, 78, 132, 255), (92, 84, 108, 255), (58, 44, 40, 255)


def main():
    HERE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)

        def pxw(*args):
            r = subprocess.run([sys.executable, str(PXW), *map(str, args)], cwd=work, capture_output=True, text=True)
            print("$ python pxw.py %s\n%s$ echo $?\n%d\n" % (" ".join(map(str, args)), r.stdout or r.stderr, r.returncode))
            if r.returncode > 1:
                sys.exit(r.returncode)

        def put(a, name):
            Image.fromarray(np.asarray(a, np.uint8), "RGBA").save(work / name)

        def row(names, out, k, bg=PAPER, gap=4, top=False):
            ims = [Image.open(work / n).convert("RGBA") for n in names]
            w, h = sum(i.width for i in ims) + gap * (len(ims) + 1), max(i.height for i in ims) + 2 * gap
            sheet, x = Image.new("RGBA", (w, h), bg), gap
            for i in ims:
                sheet.alpha_composite(i, (x, gap if top else h - gap - i.height))
                x += i.width + gap
            sheet.resize((w * k, h * k), Image.NEAREST).convert("RGB").save(HERE / out, optimize=True)

        room(work, pxw)
        chest(pxw, put, row)
        boat(pxw, put, row)
        shelf(work, pxw, put, row)
        half_vector(work, pxw, put, row)
        figure(pxw, put, row)
        versions(work, pxw, put, row)
        pxw("ramp", "--base", "3a7bd5", "--wheel", "6", "--png", "wheel.png")
        row(["wheel.png"], "wheel.png", 6, gap=0)
        answers(work, pxw, put)


def room(work, pxw):
    """A bed, a table with a lamp on it, a chair and a drawer front sunk into its cabinet."""
    parts = [{"name": "floor", "at": [0, 0, -0.2], "size": [4, 4, 0.2], "color": "b9a58a"},
             {"name": "bed", "at": [0.6, 0.4, 0], "size": [1.2, 2.2, 0.5], "color": "c85a5a"},
             {"name": "pillow", "at": [0.8, 0.8, 0.5], "size": [0.8, 0.5, 0.12], "color": "f0ead8"},
             {"name": "table", "at": [2.2, 1.4, 0], "size": [1, 1, 0.7], "color": "a8713c"},
             {"name": "lamp", "at": [2.5, 1.7, 0.7], "size": [0.35, 0.35, 0.6], "color": "f2c84b"},
             {"name": "chair", "at": [2.4, 2.8, 0], "size": [0.6, 0.6, 0.4], "color": "5b8f6b"}]
    (work / "room.json").write_text(json.dumps(parts))
    pxw("isoorder", "room.json", "--out", "room.png")
    sunk = [{"name": "cabinet", "at": [0, 0, 0], "size": [1, 1, 1], "color": "a8713c"},
            {"name": "drawer", "at": [0.2, 0.8, 0.3], "size": [0.6, 0.4, 0.4], "color": "f2c84b"}]
    (work / "cabinet.json").write_text(json.dumps(sunk))
    pxw("isoorder", "cabinet.json", "--out", "cabinet.png")
    for name in ("room", "cabinet"):
        im = Image.open(work / (name + ".png")).convert("RGBA")
        bg = Image.new("RGBA", im.size, PAPER)
        bg.alpha_composite(im)
        bg.convert("RGB").save(HERE / ("isoorder-%s.png" % name), optimize=True)


def chest(pxw, put, row):
    """A cross sheet for a wooden chest, and the same sheet with the back face left unpainted in another wood."""
    n, rng = 16, np.random.default_rng(5)
    dark, mid, light, iron, lock = (74, 46, 30, 255), (150, 98, 54, 255), (182, 126, 72, 255), (96, 100, 116, 255), (240, 200, 80, 255)

    def face(front=False, tone=mid):
        f = np.zeros((n, n, 4), np.uint8)
        f[:] = tone
        f[3::4] = dark
        f[1::4][rng.random((4, n)) < 0.3] = light
        f[:, [0, -1]] = f[[0, -1]] = iron
        if front:
            f[6:10, 6:10] = iron
            f[7:9, 7:9] = lock
        return f

    net = np.zeros((3 * n, 4 * n, 4), np.uint8)
    for c, r, front in ((1, 0, False), (0, 1, False), (1, 1, True), (2, 1, False), (3, 1, False), (1, 2, False)):
        net[r * n:r * n + n, c * n:c * n + n] = face(front)
    put(net, "chest.png")
    pxw("cubenet", "chest.png", "chest", "--zoom", "4")
    row(["chest.png", "chest/preview.png"], "cubenet.png", 4, gap=6)


def boat(pxw, put, row):
    a = np.zeros((24, 32, 4), np.uint8)
    sail, sailsh, hull, hullsh = (244, 236, 214, 255), (206, 190, 166, 255), (176, 74, 58, 255), (122, 46, 48, 255)
    a[1:18, 15] = INK
    for y in range(2, 16):
        a[y, 16:17 + (y - 2) * 11 // 14] = sail
        a[y, max(4, 15 - (y - 2) * 8 // 14):15] = sailsh
    for i, y in enumerate(range(18, 23)):
        a[y, 3 + i:29 - i] = hull if i < 3 else hullsh
    a[18, 3:29] = INK
    put(a, "boat.png")
    pxw("reflect", "boat.png", "--out", "boat-water.png", "--dither", "bayer4", "--density", "0.6", "--jitter", "1", "--jitter-p", "0.4", "--seed", "4")
    row(["boat.png", "boat-water.png"], "reflect.png", 8, bg=(52, 92, 128, 255), top=True)


def shelf(work, pxw, put, row):
    """An L-shaped counter seen from above: its two arms meet the ground in different rows."""
    a = np.zeros((40, 44, 4), np.uint8)
    top, front = (206, 160, 104, 255), (134, 88, 56, 255)
    a[4:12, 2:42], a[12:19, 2:42] = top, front
    a[4:30, 2:14], a[30:37, 2:14] = top, front
    a[4, 2:42] = a[36, 2:14] = a[18, 14:42] = a[4:37, 2] = a[4:19, 41] = a[18:37, 13] = INK
    put(a, "counter.png")
    pxw("ysort", "counter.png")
    pxw("ysort", "counter.png", "--split", "--slices", "pieces")
    row(["counter.png"] + sorted("pieces/" + p.name for p in (work / "pieces").glob("*.png")), "ysort.png", 6)


def half_vector(work, pxw, put, row):
    """A helmet and a shield drawn smooth at full size on a body of 8 px blocks: the usual half-vector render."""
    k, a = 8, np.zeros((256, 256, 4), np.uint8)
    a[:] = (200, 214, 224, 255)
    for y0, y1, x0, x1, c in ((15, 27, 9, 23, INK), (16, 26, 10, 22, COAT), (16, 26, 18, 22, COATSH), (27, 31, 11, 15, INK), (27, 31, 17, 21, INK)):
        a[y0 * k:y1 * k, x0 * k:x1 * k] = c
    yy, xx = np.mgrid[0:256, 0:256]
    d = np.hypot(xx - 128, yy - 76)
    shade = np.clip(1.15 - np.hypot(xx - 104, yy - 48) / 130, 0.3, 1)[..., None]
    for r, col in ((60, np.array(INK[:3]) * np.ones_like(shade)), (55, np.array((226, 96, 84)) * shade), (30, np.array((120, 190, 220)) * shade)):
        m = np.clip(r - d, 0, 1)[..., None]
        a[..., :3] = a[..., :3] * (1 - m) + col * m
    for r, col in ((38, INK[:3]), (34, (232, 190, 92)), (16, (150, 104, 48))):
        m = np.clip(r - np.hypot(xx - 70, yy - 172), 0, 1)[..., None]
        a[..., :3] = a[..., :3] * (1 - m) + np.array(col) * m
    put(a, "render.png")
    pxw("offgrid", "render.png", "--heatmap", "heat.png", "--fix", "fixed.png", "--height", "32", "--colours", "12")
    Image.open(work / "fixed.png").resize((256, 256), Image.NEAREST).save(work / "fixed-8x.png")
    row(["render.png", "heat.png", "fixed-8x.png"], "offgrid.png", 1, gap=8)


def figure(pxw, put, row):
    """A walker cut from a lavender wall: wall left between the legs, haze at the feet, a pinhole and loose specks."""
    wall = (176, 160, 214, 255)
    a = np.zeros((48, 32, 4), np.uint8)
    a[3:14, 10:22], a[4:13, 11:21] = INK, SKIN
    a[3:7, 10:22] = HAIR
    a[9, 14] = a[9, 18] = INK
    a[14:31, 8:24], a[15:30, 9:23] = INK, COAT
    a[15:30, 19:23] = COATSH
    a[30:43, 9:14] = a[30:43, 18:23] = TROUSER
    a[42:45, 8:14] = a[42:45, 18:25] = SHOE
    clean = a.copy()
    a[31:42, 14:18] = wall
    a[45, 7:26] = wall
    a[44, 14:18] = wall
    a[22, 13] = 0
    put(a, "cut.png")
    pxw("debris", "cut.png", "--bg", "b0a0d6")
    put(a, "cut-clean.png")
    pxw("debris", "cut-clean.png", "--bg", "b0a0d6", "--fix")
    b = clean.copy()
    b[10:12, 27:29] = HAIR
    b[38, 3] = TROUSER
    put(b, "frame.png")
    put(b, "frame-clean.png")
    pxw("islands", "frame.png")
    pxw("islands", "frame-clean.png", "--fix")
    row(["cut.png", "cut-clean.png", "frame.png", "frame-clean.png"], "debris-islands.png", 6, bg=(250, 214, 120, 255))


def versions(work, pxw, put, row):
    """One rocket with two loads, as a 3D program would render it: every sheet learns its own hull colours, or shares them."""
    n, s = 64, 8
    yy, xx = np.mgrid[0:n * s, 0:n * s] / s
    hull, load = (abs(xx - 32) < 10) & (yy > 10) & (yy < 58), (abs(xx - 32) < 8) & (abs(yy - 24) < 8)
    for name, cargo in (("gold", (230, 190, 70)), ("green", (70, 190, 120))):
        pic, ids = np.zeros((n * s, n * s, 4)), np.zeros((n * s, n * s, 4))
        for where, colour, light, part in ((hull, (150, 160, 182), 1.1 - abs(xx - 27) / 22, (255, 0, 0, 255)),
                                           (hull & (yy > 44), (176, 70, 58), 1.1 - abs(xx - 27) / 22, (255, 0, 0, 255)),
                                           (load, cargo, 1.15 - abs(yy - 20) / 14, (0, 255, 0, 255))):
            pic[where] = np.c_[np.clip(np.outer(light[where], colour), 0, 255), np.full(where.sum(), 255)]
            ids[where] = part
        (work / name).mkdir()
        put(pic, name + "/beauty_E_000.png")
        put(ids, name + "/id_E_000.png")
        (work / name / "directions.json").write_text(json.dumps({
            "passes": ["beauty", "id"], "canvas_px": [n, n], "render_scale": s, "pivot_px": [32, 58], "frames": 1,
            "directions": [{"name": "E", "facing_deg": 90}], "parts": {"hull": [255, 0, 0], "cargo": [0, 255, 0]}}))
        pxw("rendersheet", name, "own-" + name, "--name", "ship")
    both = "from:own-gold/ship.png,own-green/ship.png"
    for name in ("gold", "green"):
        pxw("rendersheet", name, "one-" + name, "--name", "ship", "--palette", both)
    pxw("rendersheet", "green", "first-green", "--name", "ship", "--palette", "from:own-gold/ship.png")
    small = ~load.reshape(n, s, n, s).any((1, 3))
    for a, b in (("own-gold", "own-green"), ("one-gold", "one-green")):
        x, y = (np.array(Image.open(work / k / "ship.png").convert("RGBA")) for k in (a, b))
        print("%s and %s: %d of %d hull pixels differ\n" % (a, b, ((x != y).any(-1) & small).sum(), (small & (x[..., 3] > 0)).sum()))
    names = []
    for k in ("own-gold", "own-green", "one-gold", "one-green", "first-green"):
        Image.open(work / k / "ship.png").convert("RGBA").crop((18, 8, 46, 60)).save(work / (k + ".png"))
        names.append(k + ".png")
    row(names, "versions.png", 6)


def answers(work, pxw, put):
    """The checks that answer in numbers only: a swinging arm, a dark floor, loops of several lengths, line craft."""
    still = np.array(Image.open(work / "frame-clean.png"))
    arm = (slice(17, 30), slice(20, 24))

    def moved(rows, dx):
        f = still.copy()
        part = f[rows, arm[1]].copy()
        f[rows, arm[1]] = 0
        f[rows, arm[1].start + dx:arm[1].stop + dx] = part
        return f

    put(moved(arm[0], 3), "whole.png")
    put(moved(slice(17, 27), 3), "torn.png")
    pxw("rigid", "frame-clean.png", "whole.png", "torn.png", "--box", "20,24,24,30")
    extra = still.copy()
    extra[16:28, 26:31] = COAT
    put(extra, "extra-arm.png")
    pxw("intact", "frame-clean.png", "whole.png", "extra-arm.png")
    mask = np.zeros_like(still)
    mask[14:31, 14:24] = 255
    put(mask, "arm-mask.png")
    pxw("limbcut", "frame-clean.png", "arm-mask.png", "--hand", "20,27,24,31")
    floor = np.zeros((32, 32, 4), np.uint8)
    floor[:] = (70, 76, 96, 255)
    put(floor, "floor.png")
    pxw("legible", "frame-clean.png", "--bg", "floor.png", "--tint", "110,110,150", "--frame-size", "32x48")
    pxw("loopplan", "6", "8", "12", "--ms", "100", "--instances", "4")
    pxw("clusters", "boat.png")
    pxw("aa", "boat.png")
    put(np.repeat(np.repeat(chest_top(), 1, 0), 1, 1), "top.png")
    pxw("iso", "top.png", "top-iso.png", "--scale", "2")
    size = "%dx%d" % Image.open(work / "top-iso.png").size
    pxw("isolines", "top-iso.png", "--tile", size)


def chest_top():
    a = np.zeros((16, 16, 4), np.uint8)
    a[:] = (150, 98, 54, 255)
    a[3::4] = (74, 46, 30, 255)
    return a


if __name__ == "__main__":
    main()
