"""Rebuild the README and wiki gallery: every picture is drawn here in code and run through pxw.py.

The pictures live in the wiki (the repository keeps only its banner). Run from the repository root:
    python .github/make_gallery.py ../pixelwright.wiki/images/recipes
Needs numpy and Pillow. Writes PNG and GIF files into that folder, replacing the ones there; nothing else changes.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(sys.argv[1] if len(sys.argv) > 1 else "gallery").resolve()
HERE.mkdir(parents=True, exist_ok=True)
PXW = Path(__file__).resolve().parents[1] / "skills" / "pixelwright" / "scripts" / "pxw.py"
WORK = Path(tempfile.mkdtemp(prefix="pxw-gallery-"))

INK, CAP, CAPHI, SPOT = [40, 24, 36], [200, 52, 56], [236, 104, 96], [248, 240, 226]
STEM, STEMSH, GROUND = [232, 214, 180], [184, 158, 128], [244, 242, 236]


def pxw(*args):
    r = subprocess.run([sys.executable, str(PXW), *map(str, args)], cwd=WORK, capture_output=True, text=True)
    if r.returncode not in (0, 1):
        sys.exit("pxw.py %s failed:\n%s%s" % (args[0], r.stdout, r.stderr))
    return r.stdout


def save(a, name):
    Image.fromarray(np.asarray(a, np.uint8), "RGBA").save(WORK / name)


def big(src, name, k, bg=None):
    """Nearest-neighbour upscale into the gallery folder; bg fills transparency so GitHub's dark theme reads it."""
    im = Image.open(src).convert("RGBA")
    if bg:
        base = Image.new("RGBA", im.size, bg)
        base.alpha_composite(im)
        im = base
    im.resize((im.width * k, im.height * k), Image.NEAREST).save(HERE / name)


def mushroom():
    a = np.zeros((20, 20, 4), np.uint8)
    yy, xx = np.mgrid[0:20, 0:20]
    a[((((xx - 9.5) / 9.6) ** 2 + ((yy - 8.5) / 8.0) ** 2 <= 1) & (yy <= 10))
      | ((xx >= 6) & (xx <= 13) & (yy >= 9) & (yy <= 19))] = INK + [255]
    cap_in = (((xx - 9.5) / 8.4) ** 2 + ((yy - 8.5) / 6.9) ** 2 <= 1) & (yy <= 9)
    stem_in = (xx >= 7) & (xx <= 12) & (yy >= 11) & (yy <= 18)
    a[stem_in] = STEM + [255]
    a[stem_in & (xx >= 11)] = STEMSH + [255]
    a[cap_in] = CAP + [255]
    a[cap_in & (yy <= 4) & (xx <= 9)] = CAPHI + [255]
    for y, x in ((3, 11), (6, 4), (6, 14)):
        a[y:y + 2, x:x + 2] = SPOT + [255]
    return a


def render(a, s=6, off=4, pad=8, seed=11):
    """What an image model hands back: 6x, offset, near-white ground, blurred and noised."""
    b = np.repeat(np.repeat(a, s, 0), s, 1)
    h, w = b.shape[:2]
    c = np.zeros((h + off + pad, w + off + pad, 4), np.uint8)
    c[...] = GROUND + [255]
    m = b[..., 3] > 0
    c[off:off + h, off:off + w][m] = b[m]
    c = np.array(Image.fromarray(c, "RGBA").filter(ImageFilter.GaussianBlur(1.0))).astype(np.int16)
    c[..., :3] += np.random.default_rng(seed).integers(-6, 7, c[..., :3].shape).astype(np.int16)
    return np.clip(c, 0, 255)


def grass():
    rng = np.random.default_rng(3)
    a = np.zeros((16, 16, 4), np.uint8)
    a[...] = [56, 140, 64, 255]
    yy, xx = np.mgrid[0:16, 0:16]
    a[rng.random((16, 16)) < 0.45 * (1 - xx / 16)] = [36, 100, 48, 255]
    a[rng.random((16, 16)) < 0.25 * (yy / 16)] = [110, 180, 80, 255]
    return a


def knight():
    """A 16x24 standing figure: helmet rows 2-7, chest 9-14, hips 15, legs 16-23."""
    a = np.zeros((24, 16, 4), np.uint8)
    steel, dark, cloth, skin = [168, 176, 192, 255], [64, 68, 88, 255], [56, 92, 168, 255], [236, 188, 148, 255]
    a[1:8, 5:11] = dark
    a[2:7, 6:10] = steel
    a[4, 7:9] = skin
    a[8:16, 3:13] = dark
    a[9:15, 4:12] = cloth
    a[10:13, 7:9] = [240, 208, 80, 255]
    a[16:24, 4:7] = dark
    a[16:24, 9:12] = dark
    a[17:23, 5:6] = steel
    a[17:23, 10:11] = steel
    return a


def tiled(src, name, n=3, k=4):
    im = Image.open(src).convert("RGBA")
    out = Image.new("RGBA", (im.width * n, im.height * n))
    for y in range(n):
        for x in range(n):
            out.paste(im, (x * im.width, y * im.height))
    out.resize((out.width * k, out.height * k), Image.NEAREST).save(HERE / name)


def main():
    for p in HERE.glob("*.png"):
        p.unlink()
    for p in HERE.glob("*.gif"):
        p.unlink()
    m = mushroom()
    save(render(m), "render.png")
    Image.open(WORK / "render.png").save(HERE / "make-render.png")
    (WORK / "recipe.json").write_text(json.dumps(
        {"id": "mushroom", "input": "render.png", "palette": 8, "crop": {"pad": 1, "size": "32x32"}}))
    pxw("make", "recipe.json", "out")
    big(WORK / "out" / "mushroom.png", "make-sprite-8x.png", 8)

    pxw("palette", "out/mushroom.png", "pico.png", "--palette", "pico-8")
    big(WORK / "pico.png", "palette-pico8-8x.png", 8)

    pxw("rotate", "out/mushroom.png", "rot.png", "--deg", "30")
    big(WORK / "rot.png", "rotate-30-8x.png", 8)

    pxw("ramp", "--base", "3a7bd5", "--steps", "6", "--gpl", "ramp.gpl")
    cols = [l.split()[:3] for l in (WORK / "ramp.gpl").read_text().splitlines()
            if l[:1].isdigit() or l[:1] == " "]
    sw = np.zeros((1, len(cols), 4), np.uint8)
    for i, c in enumerate(cols):
        sw[0, i] = [int(v) for v in c] + [255]
    Image.fromarray(sw, "RGBA").resize((len(cols) * 32, 32), Image.NEAREST).save(HERE / "ramp-blue.png")

    save(grass(), "grass.png")
    pxw("tile", "grass.png", "grass-tile.png")
    tiled(WORK / "grass.png", "tile-before-3x3.png")
    tiled(WORK / "grass-tile.png", "tile-after-3x3.png")
    pxw("iso", "grass-tile.png", "iso.png", "--scale", "2")
    big(WORK / "iso.png", "iso-4x.png", 4)

    pxw("normals", "out/mushroom.png", "nrm", "--relit")
    big(WORK / "nrm" / "mushroom_relit.png", "normals-relit-6x.png", 6, bg=(28, 28, 36, 255))

    save(knight(), "knight.png")
    pxw("idle-breathe", "knight.png", "idle", "--frames", "8", "--neck-row", "8", "--chest-row", "11",
        "--hip-row", "15", "--name", "knight")
    frames = sorted((WORK / "idle").glob("**/knight_*.png"), key=lambda f: int(f.stem.split("_")[1]))
    out = []
    for f in frames:
        im = Image.open(f).convert("RGBA")
        bgc = Image.new("RGBA", im.size, (236, 232, 224, 255))
        bgc.alpha_composite(im)
        out.append(bgc.resize((im.width * 8, im.height * 8), Image.NEAREST).convert("P"))
    out[0].save(HERE / "idle-breathe-8x.gif", save_all=True, append_images=out[1:], duration=140, loop=0)
    print("gallery written to", HERE, "from", WORK)
    shutil.rmtree(WORK, ignore_errors=True)


if __name__ == "__main__":
    main()
