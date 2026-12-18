"""Rebuild the wiki Effects Catalog: forty-six animated GIFs, every one drawn here in code and run through pxw.py.

Run from the repository root:
    python .github/make_effects.py ../pixelwright.wiki/images/effects
Needs numpy and Pillow. Writes GIF files into that folder, overwriting its own and leaving any others.
"""
import colorsys
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_gallery import mushroom  # noqa: E402  same sprite as the README gallery

HERE = Path(sys.argv[1] if len(sys.argv) > 1 else "effects").resolve()
HERE.mkdir(parents=True, exist_ok=True)
PXW = Path(__file__).resolve().parents[1] / "skills" / "pixelwright" / "scripts" / "pxw.py"
WORK = Path(tempfile.mkdtemp(prefix="pxw-effects-"))
BG = (30, 30, 42, 255)
MIN_SIDE = 512  # every GIF is at least this wide or tall: no postage stamps in the catalog

# The heroine's colours, light from the upper left: ink, hair (3), skin (3), dress (3), belt, boots, eyes.
INK = [38, 24, 34, 255]
HAIR = [[96, 52, 34, 255], [150, 86, 48, 255], [196, 128, 70, 255]]
SKIN = [[198, 128, 104, 255], [238, 178, 146, 255], [255, 216, 186, 255]]
DRESS = [[34, 74, 120, 255], [52, 112, 170, 255], [96, 160, 214, 255]]
BELT, BOOT, EYE = [224, 176, 72, 255], [70, 46, 40, 255], [40, 64, 96, 255]


def outline(a, ink=INK):
    """Add a one-pixel ink outline around every opaque shape (4-neighbour), the classic sprite edge."""
    on = a[..., 3] > 0
    ring = np.zeros_like(on)
    ring[1:] |= on[:-1]
    ring[:-1] |= on[1:]
    ring[:, 1:] |= on[:, :-1]
    ring[:, :-1] |= on[:, 1:]
    a[ring & ~on] = ink
    return a


def woman(lf=0, rf=0, bob=0):
    """A 32x48 woman in a blue dress: neck row 16, chest row 21, hips row 28.

    lf, rf shift the left and right leg sideways (a stride); bob lifts the body one row for a step."""
    a = np.zeros((48, 32, 4), np.uint8)
    yy, xx = np.mgrid[0:48, 0:32]
    # long hair behind the shoulders
    back = (((xx - 15.5) / 8.5) ** 2 + ((yy - 10) / 9) ** 2 <= 1) | ((xx >= 8) & (xx <= 23) & (yy >= 10) & (yy <= 22))
    a[back] = HAIR[0]
    a[back & (xx < 13)] = HAIR[1]
    # arms
    for x0 in (7, 22):
        a[17:31, x0:x0 + 3] = SKIN[1]
        a[17:31, x0 + 2 if x0 == 22 else x0] = SKIN[0] if x0 == 22 else SKIN[2]
    # dress: bodice, belt, flared skirt
    a[17:27, 10:22] = DRESS[1]
    a[17:27, 10:13] = DRESS[2]
    a[17:27, 19:22] = DRESS[0]
    a[17, 10:22] = DRESS[2]
    a[27:29, 10:22] = BELT
    for y in range(29, 40):
        f = (y - 29) // 3
        x0, x1 = 10 - f, 22 + f
        a[y, x0:x1] = DRESS[1]
        a[y, x0:x0 + 3] = DRESS[2]
        a[y, x1 - 3:x1] = DRESS[0]
        a[y, 15:17] = DRESS[0] if y > 31 else DRESS[1]  # a centre fold
    a[39, 7:25] = DRESS[0]
    # legs and boots
    for x0, d, toe in ((12, lf, -1), (17, rf, 1)):
        x = x0 + d
        a[40:45, x:x + 3] = SKIN[1]
        a[40:45, x] = SKIN[2]
        a[45:48, min(x, x + toe):max(x + 3, x + 3 + toe)] = BOOT
    # neck and face
    a[14:17, 14:18] = SKIN[0]
    face = (((xx - 15.5) / 5.2) ** 2 + ((yy - 9) / 6) ** 2 <= 1)
    a[face] = SKIN[1]
    a[face & (xx <= 13) & (yy <= 9)] = SKIN[2]
    a[face & (xx >= 19)] = SKIN[0]
    a[9:11, 12] = EYE
    a[9:11, 18] = EYE
    a[8, 12] = a[8, 18] = INK
    a[12, 15:17] = [190, 80, 86, 255]  # mouth
    a[11, 11] = a[11, 19] = [236, 150, 140, 255]  # blush
    # fringe over the brow and a parting
    fringe = (((xx - 15.5) / 6.8) ** 2 + ((yy - 6) / 4.6) ** 2 <= 1) & (yy <= 6)
    a[fringe] = HAIR[1]
    a[fringe & (xx <= 13) & (yy <= 4)] = HAIR[2]
    a[2:5, 16] = HAIR[0]
    a[7, 10] = a[7, 21] = HAIR[1]
    a = outline(a)
    if bob:
        a = np.concatenate([a[bob:], np.zeros((bob, 32, 4), np.uint8)])
        a[40:] = outline_legs(lf, rf)[40:]
    return a


def outline_legs(lf, rf):
    """Legs only, so a bobbing body keeps its feet on the ground."""
    a = np.zeros((48, 32, 4), np.uint8)
    for x0, d, toe in ((12, lf, -1), (17, rf, 1)):
        x = x0 + d
        a[39:45, x:x + 3] = SKIN[1]
        a[39:45, x] = SKIN[2]
        a[45:48, min(x, x + toe):max(x + 3, x + 3 + toe)] = BOOT
    return outline(a)


def pxw(*args):
    r = subprocess.run([sys.executable, str(PXW), *map(str, args)], cwd=WORK, capture_output=True, text=True)
    if r.returncode not in (0, 1) or '"ok": false' in r.stdout:
        sys.exit("pxw.py %s failed:\n%s%s" % (args[0], r.stdout, r.stderr))
    return r.stdout


def save(a, name):
    Image.fromarray(np.asarray(a, np.uint8), "RGBA").save(WORK / name)
    return WORK / name


def frames_in(d, stem=""):
    """Frame PNGs under d in numeric order (skips sheets and previews)."""
    fs = [f for f in Path(d).rglob("*.png") if re.search(r"_(\d+)$", f.stem) and f.stem.startswith(stem)
          and "sheet" not in f.stem]
    return sorted(fs, key=lambda f: int(re.search(r"_(\d+)$", f.stem).group(1)))


def sheet(js):
    """Frames of a pxw sheet JSON, in order."""
    js = Path(js)
    d = json.loads(js.read_text())
    img = Image.open(js.parent / d["image"]).convert("RGBA")
    return [img.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])) for f in d["frames"]]


def gif(ims, name, k=8, ms=100, bg=BG, pad=2):
    """Composite each frame on bg with a border, upscale nearest, write a looping GIF."""
    ims = [i if isinstance(i, Image.Image) else Image.open(i) for i in ims]
    ims = [i.convert("RGBA") for i in ims]
    w = max(i.width for i in ims) + 2 * pad
    h = max(i.height for i in ims) + 2 * pad
    k = max(k, -(-MIN_SIDE // max(w, h)))
    out = []
    for im in ims:
        c = Image.new("RGBA", (w, h), bg)
        c.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
        out.append(c.resize((w * k, h * k), Image.NEAREST).convert("RGB").quantize(colors=255, method=Image.MEDIANCUT,
                                                                                    dither=Image.NONE))
    durs = ms if isinstance(ms, list) else [ms] * len(out)
    out[0].save(HERE / name, save_all=True, append_images=out[1:], duration=durs, loop=0, disposal=1)
    print("wrote", name, len(out), "frames")


def gem():
    """A 16x16 faceted gem."""
    a = np.zeros((16, 16, 4), np.uint8)
    yy, xx = np.mgrid[0:16, 0:16]
    body = (abs(xx - 7.5) + abs(yy - 8) * 0.9 <= 7.2)
    a[body] = [24, 30, 70, 255]
    inner = (abs(xx - 7.5) + abs(yy - 8) * 0.9 <= 6.0)
    a[inner] = [60, 110, 220, 255]
    a[inner & (xx < 8) & (yy < 8)] = [120, 180, 255, 255]
    a[inner & (xx >= 8) & (yy >= 8)] = [36, 70, 160, 255]
    a[4:6, 5:7] = [235, 245, 255, 255]
    return a


def slime():
    a = np.zeros((14, 18, 4), np.uint8)
    yy, xx = np.mgrid[0:14, 0:18]
    out = (((xx - 8.5) / 8.6) ** 2 + ((yy - 13) / 11.5) ** 2 <= 1)
    a[out] = [20, 60, 30, 255]
    inn = (((xx - 8.5) / 7.5) ** 2 + ((yy - 13) / 10.4) ** 2 <= 1)
    a[inn] = [80, 190, 90, 255]
    a[inn & (yy > 9)] = [50, 140, 64, 255]
    a[4:6, 4:6] = [190, 250, 180, 255]
    a[7:9, 6:7] = [20, 30, 24, 255]
    a[7:9, 11:12] = [20, 30, 24, 255]
    return a


def crate_slices(n=None):
    """Bottom-first slices of a cottage for a sprite stack: stone plinth, timber-framed walls with windows and a
    door, a tiled gable roof with an overhang, and a chimney. 36 px footprint, 34 slices, faces shaded by hand
    (stack does no lighting)."""
    s, W0, W1 = 36, 7, 29            # footprint, wall box from W0 to W1-1
    wall_h, roof_h = 16, 13
    n = 3 + wall_h + roof_h + 2      # plinth + walls + roof + chimney top
    out = np.zeros((s * n, s, 4), np.uint8)
    yy, xx = np.mgrid[0:s, 0:s]

    def box(a, x0, y0, x1, y1, col, edge=None):
        a[y0:y1, x0:x1] = col
        if edge is not None:
            a[y0:y1, x0:x1][[0, -1], :] = edge
            a[y0:y1, x0:x1][:, [0, -1]] = edge

    for i in range(n):
        a = np.zeros((s, s, 4), np.uint8)
        if i < 3:  # stone plinth, a course pattern so it reads as stone
            box(a, W0 - 1, W0 - 1, W1 + 1, W1 + 1, [128, 124, 118, 255], [92, 88, 84, 255])
            ring = ((xx == W0 - 1) | (xx == W1) | (yy == W0 - 1) | (yy == W1)) & (a[..., 3] > 0)
            a[ring & ((xx + yy + i * 3) % 5 == 0)] = [150, 146, 138, 255]
            # path stones in front of the door
            if i == 0:
                for k, x in enumerate(range(15, 21, 2)):
                    a[W1 + 1:W1 + 4, x:x + 2] = [140 - k * 6, 132 - k * 6, 120, 255]
        elif i < 3 + wall_h:  # walls
            h = i - 3
            plaster, timber = [228, 214, 186, 255], [92, 58, 38, 255]
            box(a, W0, W0, W1, W1, plaster, timber)
            a[W0 + 1:W1 - 1, W0 + 1:W1 - 1] = [200, 186, 160, 255]  # interior shows between slices
            if h in (0, 7, 15):  # sill and top beams run all round
                box(a, W0, W0, W1, W1, timber, [70, 42, 28, 255])
                a[W0 + 1:W1 - 1, W0 + 1:W1 - 1] = [200, 186, 160, 255]
            for x in (W0, W0 + 7, W0 + 14, W1 - 1):  # posts on the long faces
                a[W0, x] = a[W1 - 1, x] = timber
            for y in (W0, W0 + 11, W1 - 1):
                a[y, W0] = a[y, W1 - 1] = timber
            if 3 <= h <= 6 or 9 <= h <= 13:  # windows with a frame and a glint
                glass = [70, 120, 170, 255] if h not in (5, 12) else [150, 200, 235, 255]
                for x0 in (W0 + 2, W1 - 6):
                    a[W1 - 1, x0:x0 + 4] = glass
                    a[W0, x0:x0 + 4] = glass
                    a[W1 - 1, x0 - 1] = a[W1 - 1, x0 + 4] = timber
                for y0 in (W0 + 4, W0 + 15):
                    a[y0:y0 + 3, W0] = glass
                    a[y0:y0 + 3, W1 - 1] = glass
            if h <= 9:  # door, centred on the south face
                a[W1 - 1, 16:20] = [120, 72, 40, 255] if h < 9 else timber
                if h == 4:
                    a[W1 - 1, 19] = [230, 200, 90, 255]  # knob
            if h in (3, 10):  # flower boxes under the south windows
                for x0 in (W0 + 2, W1 - 6):
                    a[W1, x0 - 1:x0 + 5] = [110, 70, 40, 255] if h == 3 else [0, 0, 0, 0]
            if h == 4:
                for x0 in (W0 + 2, W1 - 6):
                    for k in range(5):
                        a[W1, x0 + k] = [[220, 70, 90, 255], [250, 200, 60, 255], [90, 170, 80, 255]][k % 3]
        elif i < 3 + wall_h + roof_h:  # gable roof, ridge east-west, 2 px overhang, tile courses
            m = i - 3 - wall_h
            y0, y1 = W0 - 2 + m, W1 + 2 - m
            if y1 - y0 >= 2:
                tile = [176, 64, 52, 255] if m % 2 else [150, 52, 44, 255]
                a[y0:y1, W0 - 2:W1 + 2] = tile
                a[y0 + 1:y1 - 1, W0 - 1:W1 + 1] = [120, 44, 38, 255]
                a[y0, W0 - 2:W1 + 2] = [206, 90, 70, 255]        # lit south-facing eave edge
                a[y1 - 1, W0 - 2:W1 + 2] = [206, 90, 70, 255]
                a[y0:y1, [W0 - 2, W1 + 1]] = [100, 36, 30, 255]  # verge boards
                if y1 - y0 <= 3:
                    a[y0:y1, W0 - 2:W1 + 2] = [96, 34, 28, 255]  # ridge cap
                # gable ends: plaster triangle inside the roof
                a[max(y0, W0) + 1:min(y1, W1) - 1, W0] = [228, 214, 186, 255]
                a[max(y0, W0) + 1:min(y1, W1) - 1, W1 - 1] = [228, 214, 186, 255]
        # chimney rises through the roof on the east side
        if i >= 3 + wall_h + 2:
            box(a, 23, 11, 27, 15, [140, 84, 70, 255], [96, 56, 48, 255])
            if i == n - 1:
                a[12:14, 24:26] = [30, 24, 24, 255]
        out[i * s:(i + 1) * s] = a
    return out


def layers(w=192, h=96):
    """Back-to-front parallax layers: sky, far hills, near hills, grass."""
    yy, xx = np.mgrid[0:h, 0:w]
    sky = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        t = y / h
        sky[y] = [int(40 + 60 * t), int(40 + 70 * t), int(100 + 80 * t), 255]
    sky[(xx * 7 + yy * 13) % 97 == 0] = [255, 250, 220, 255]
    sky = (sky // 16) * 16  # banded, few colours
    far = np.zeros((h, w, 4), np.uint8)
    u = h / 48
    top = (u * 22 + u * 6 * np.sin(xx * 2 * np.pi / w * 2) + u * 3 * np.sin(xx * 2 * np.pi / w * 5)).astype(int)
    far[yy >= top] = [70, 80, 140, 255]
    near = np.zeros((h, w, 4), np.uint8)
    top2 = (u * 32 + u * 5 * np.sin(xx * 2 * np.pi / w * 3 + 1)).astype(int)
    near[yy >= top2] = [40, 110, 80, 255]
    near[yy == top2] = [80, 160, 100, 255]
    ground = np.zeros((h, w, 4), np.uint8)
    g = int(u * 42)
    ground[yy >= g] = [60, 40, 30, 255]
    ground[(yy >= g + 2) & ((xx * 5 + yy * 3) % 11 == 0)] = [84, 58, 42, 255]
    ground[(yy == g) | (yy == g + 1)] = [110, 190, 80, 255]
    ground[(yy == g - 1) & (xx % 6 == 0)] = [110, 190, 80, 255]
    ground[(yy == g - 2) & (xx % 12 == 0)] = [150, 220, 110, 255]
    return [save(a, n) for a, n in ((sky, "l0.png"), (far, "l1.png"), (near, "l2.png"), (ground, "l3.png"))]


def model_gif():
    """What an image model hands back for 'pixel fireball': 5x, soft, noisy, drifting, on magenta."""
    rng = np.random.default_rng(5)
    ims = []
    for f in range(8):
        a = np.zeros((20, 20, 4), np.uint8)
        yy, xx = np.mgrid[0:20, 0:20]
        r = np.hypot(xx - 10 + 1.5 * np.sin(f * np.pi / 4), yy - 11)
        flick = 6.5 + np.sin(f * np.pi / 2) * 0.8 + np.sin(np.arctan2(yy - 11, xx - 10) * 5 + f) * 1.2
        a[r <= flick] = [200, 40, 20, 255]
        a[r <= flick - 2] = [250, 130, 30, 255]
        a[r <= flick - 4] = [255, 230, 140, 255]
        b = np.repeat(np.repeat(a, 5, 0), 5, 1)
        c = np.zeros((108, 108, 4), np.uint8)
        c[...] = [255, 0, 255, 255]
        m = b[..., 3] > 0
        off = 3 + (f % 3)
        c[off:off + 100, off:off + 100][m] = b[m]
        c = np.array(Image.fromarray(c).filter(ImageFilter.GaussianBlur(1.2))).astype(np.int16)
        c[..., :3] += rng.integers(-10, 11, c[..., :3].shape).astype(np.int16)
        ims.append(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGBA"))
    ims[0].save(WORK / "model.gif", save_all=True, append_images=ims[1:], duration=90, loop=0)
    return ims


def lit(nrm_png, src_png, steps=24):
    """Orbit a point light around the sprite using pxw's normal map, quantised to the sprite's own ramp feel."""
    n = np.asarray(Image.open(nrm_png).convert("RGB")).astype(float) / 127.5 - 1
    n[..., 1] *= -1  # pxw default is green-down (DirectX); flip to math y-up
    src = np.asarray(Image.open(src_png).convert("RGBA")).astype(float)
    h, w = src.shape[:2]
    out = []
    for i in range(steps):
        t = 2 * np.pi * i / steps
        L = np.array([np.cos(t), np.sin(t), 0.7])
        L /= np.linalg.norm(L)
        d = np.clip((n * L).sum(-1), 0, 1)
        d = np.round(d * 4) / 4  # four light bands, keeps it pixel-art
        rgb = src[..., :3] * (0.12 + 1.15 * d[..., None])
        a = np.dstack([np.clip(rgb, 0, 255), src[..., 3]]).astype(np.uint8)
        frame = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
        frame.alpha_composite(Image.fromarray(a, "RGBA"), (6, 6))
        lx, ly = int(w / 2 + 6 + np.cos(t) * (w / 2 + 4)), int(h / 2 + 6 - np.sin(t) * (h / 2 + 4))
        px = frame.load()
        px[lx, ly] = (255, 240, 160, 255)
        out.append(frame)
    return out


def gifframes(path):
    raw = Image.open(path)
    fr = []
    try:
        while True:
            fr.append(raw.convert("RGBA").copy())
            raw.seek(raw.tell() + 1)
    except EOFError:
        pass
    return fr


def write_sheet(frames, name):
    """A pxw-style sheet (one row PNG + JSON) from same-size RGBA arrays."""
    h, w = frames[0].shape[:2]
    save(np.concatenate(frames, 1), name + ".png")
    js = {"image": name + ".png", "frames": [{"x": i * w, "y": 0, "w": w, "h": h, "ms": 100}
                                            for i in range(len(frames))]}
    (WORK / (name + ".json")).write_text(json.dumps(js))
    return WORK / (name + ".json")


def panel(w, h):
    a = np.zeros((h, w, 4), np.uint8)
    a[...] = [70, 60, 90, 255]
    a[[0, -1], :] = [30, 24, 40, 255]
    a[:, [0, -1]] = [30, 24, 40, 255]
    a[1, 1:-1] = [140, 120, 170, 255]
    a[1:-1, 1] = [140, 120, 170, 255]
    a[2:-2, 2:-2] = [96, 84, 120, 255]
    for x, y in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
        a[y, x] = [240, 200, 90, 255]
    return a


def hires_art():
    """A flat 'illustration' at 128 px: a potion bottle, smooth anti-aliased edges."""
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((96, 176, 416, 496), fill=(60, 40, 90, 255))
    d.ellipse((116, 196, 396, 476), fill=(200, 60, 120, 255))
    d.ellipse((150, 230, 250, 330), fill=(255, 170, 200, 255))
    d.rectangle((206, 64, 306, 200), fill=(60, 40, 90, 255))
    d.rectangle((222, 80, 290, 210), fill=(180, 210, 230, 255))
    d.rectangle((190, 30, 322, 80), fill=(140, 90, 50, 255))
    return im.resize((128, 128), Image.LANCZOS)


def tower_views():
    """TOP, SIDE, FRONT, BACK of a round stone tower with a shingled cone roof and a pennant, one row with gaps
    on white. 40 px views, so carve makes a 40 px tall strip."""
    s = 40
    out = np.full((s, 4 * s + 3 * 4, 4), 255, np.uint8)
    yy, xx = np.mgrid[0:s, 0:s]
    c = (s - 1) / 2
    r = np.hypot(xx - c, yy - c)
    top = np.full((s, s, 4), 255, np.uint8)
    ang = np.degrees(np.arctan2(yy - c, xx - c))
    top[r <= 15.5] = [150, 60, 54, 255]
    top[(r > 14.5) & (r <= 15.5)] = [120, 46, 42, 255]                 # eave edge
    top[(r <= 15.5) & (r.astype(int) % 3 == 0)] = [184, 78, 64, 255]   # shingle rings
    top[(r <= 15.5) & ((ang + 360) % 30 < 3)] = [120, 46, 42, 255]       # roof ribs
    top[r <= 1.5] = [230, 200, 90, 255]                                  # finial
    side = np.full((s, s, 4), 255, np.uint8)
    body0 = 17                                                           # roof rows 0..16, body below
    for y in range(body0, s):
        side[y, 6:34] = [158, 150, 140, 255]
        if (y - body0) % 3 == 2:
            side[y, 6:34] = [128, 122, 114, 255]                         # stone courses
        else:
            off = 0 if ((y - body0) // 3) % 2 else 3
            side[y, 6 + off:34:6] = [128, 122, 114, 255]                 # staggered joints
        side[y, 6:9] = [112, 106, 100, 255]                              # shaded flank
        side[y, 31:34] = [186, 178, 168, 255]                            # lit flank
    side[s - 3:s, 5:35] = [110, 104, 98, 255]                            # footing
    side[body0:body0 + 2, 5:35] = [96, 90, 86, 255]                      # corbel band under the roof
    for y0 in (22, 30):                                                  # arched windows
        side[y0:y0 + 4, 18:22] = [46, 52, 84, 255]
        side[y0 - 1, 19:21] = [46, 52, 84, 255]
        side[y0 + 1, 19:21] = [240, 210, 120, 255]                       # warm light
    side[s - 7:s - 3, 18:22] = [96, 60, 36, 255]                         # door
    for row in range(body0):                                             # cone roof with an eave flare
        half = 3 + int(round(13 * row / (body0 - 1)))
        if row == body0 - 1:
            half = 16
        col = [184, 78, 64, 255] if row % 3 else [150, 60, 54, 255]
        side[row, int(c) - half + 1:int(c) + half + 1] = col
    side[0:3, 19:21] = [230, 200, 90, 255]                               # finial
    for i, v in enumerate((top, side, side, side)):
        out[:, i * (s + 4):i * (s + 4) + s] = v
    return out


def strike_frames():
    """Six 24x24 sword-swing frames: anticipation, startup, smear, follow-through x2, recovery."""
    poses = [(-150, 0), (-120, 0), (-30, 1), (40, 0), (40, 0), (0, 0)]
    out = []
    for ang, smear in poses:
        im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((5, 3, 10, 8), fill=(236, 188, 148, 255), outline=(60, 40, 40, 255))
        d.rectangle((6, 9, 9, 16), fill=(56, 92, 168, 255))
        d.line((7, 17, 5, 23), fill=(40, 40, 60, 255), width=2)
        d.line((8, 17, 10, 23), fill=(40, 40, 60, 255), width=2)
        hx, hy = 10, 11
        t = np.radians(ang)
        if smear:
            d.pieslice((hx - 12, hy - 12, hx + 12, hy + 12), -150, -30, fill=(220, 230, 255, 255))
        d.line((hx, hy, hx + 12 * np.cos(t), hy + 12 * np.sin(t)), fill=(250, 250, 255, 255), width=2)
        d.point((hx, hy), fill=(140, 90, 50, 255))
        out.append(np.asarray(im))
    return out


def main2():
    # 11 breathe: sleeping loop from a lying-down frame
    save(np.rot90(woman(), -1).copy(), "prone.png")
    pxw("breathe", "prone.png", "sleep", "--frames", "8", "--head", "right", "--name", "sleep")
    sl = frames_in(WORK / "sleep", "sleep") or sheet(next((WORK / "sleep").rglob("*.json")))
    gif(sl, "sleep-breathe.gif", k=8, ms=150, bg=(70, 70, 96, 255))

    # 12 cycle-mirror: half a walk into a full one
    half = [woman(*p) for p in ((-3, 3, 0), (-1, 1, 1), (1, -1, 0), (3, -3, 1))]
    pxw("cycle-mirror", write_sheet(half, "half").name, "mirror", "--name", "walk", "--ms", "110")
    full = sheet(next((WORK / "mirror").rglob("walk*.json")))
    pair = []
    for i, f in enumerate(full):
        c = Image.new("RGBA", (32 * 2 + 10, 48), (0, 0, 0, 0))
        c.alpha_composite(Image.fromarray(half[i % len(half)]), (0, 0))
        c.alpha_composite(f, (42, 0))
        pair.append(c)
    gif(pair, "cycle-mirror.gif", k=8, ms=130, bg=(214, 208, 222, 255))

    # 13 shadow under a hopping prop (the hop is the script's; pxw makes the shadow at each height)
    m = mushroom()
    fr = []
    for i, h in enumerate([0, 3, 6, 8, 9, 8, 6, 3, 0, 0]):
        pxw("shadow", "mush.png", "sh%d" % i, "--style", "pixel", "--width", "%.2f" % (2.4 - h * 0.1),
            "--opacity", "%.2f" % (0.6 - h * 0.035), "--name", "s")
        sh = Image.open(next((WORK / ("sh%d" % i)).rglob("*.png")))
        c = Image.new("RGBA", (40, 44), (0, 0, 0, 0))
        c.alpha_composite(sh, ((40 - sh.width) // 2, 44 - sh.height - 4))
        c.alpha_composite(Image.fromarray(m), ((40 - 20) // 2, 44 - 20 - 4 - h))
        fr.append(c)
    gif(fr, "shadow-hop.gif", k=6, ms=70, bg=(120, 170, 100, 255))

    # 14 nineslice stretch
    save(panel(12, 12), "panel.png")
    ns = []
    for i, (w, h) in enumerate([(12, 12), (20, 12), (32, 16), (40, 24), (40, 32), (28, 32), (16, 20)]):
        pxw("nineslice", "panel.png", "--size", "%dx%d" % (w, h), "--out", "ns%d.png" % i)
        ns.append(WORK / ("ns%d.png" % i))
    gif(ns + ns[-2:0:-1], "nineslice.gif", k=6, ms=180)

    # 15 carve four views, then stack turns the slices
    save(tower_views(), "views.png")
    pxw("carve", "views.png", "tower.png", "--round")
    n = Image.open(WORK / "tower.png").height // Image.open(WORK / "tower.png").width
    pxw("stack", "tower.png", "tstack.png", "--angles", "48", "--count", n, "--squash", "0.7",
        "--outline", "281c24", "--gif", "tower.gif", "--ms", "90")
    gif(gifframes(WORK / "tower.gif"), "carve-stack.gif", k=4, ms=60, bg=(214, 208, 222, 255))

    # 16 pixelize: flat hi-res art into pixel art
    hires_art().save(WORK / "potion.png")
    pxw("pixelize", "potion.png", "potion-px.png", "--height", "24", "--colours", "6")
    hi = Image.open(WORK / "potion.png")
    lo = Image.open(WORK / "potion-px.png")
    k = max(1, 128 // lo.height)
    lo_big = lo.resize((lo.width * k, lo.height * k), Image.NEAREST)
    gif([hi] * 5 + [lo_big] * 5, "pixelize.gif", k=2, ms=250, pad=6)

    # 17 ladder: one item at 32, drafted at 24 and 16
    save(np.asarray(Image.fromarray(gem()).resize((32, 32), Image.NEAREST)), "gem32.png")
    pxw("ladder", "gem32.png", "--draft", "24", "16", "--outdir", "lad")
    drafts = sorted((WORK / "lad").glob("*.png"), key=lambda p: Image.open(p).width)
    seq = drafts + [WORK / "gem32.png"]
    gif(seq + seq[-2:0:-1], "size-ladder.gif", k=8, ms=500)

    # 18 iso: a top-down tile becomes a 2:1 iso tile, then iso circles on each plane
    t = np.zeros((16, 16, 4), np.uint8)
    t[...] = [90, 150, 70, 255]
    t[(np.add.outer(np.arange(16), np.arange(16)) % 5) == 0] = [120, 190, 90, 255]
    t[[0, -1], :] = [50, 100, 50, 255]
    t[:, [0, -1]] = [50, 100, 50, 255]
    save(t, "tile.png")
    pxw("iso", "tile.png", "isotile.png", "--scale", "2")
    for pl in ("top", "left", "right"):
        pxw("isocircle", "c-%s.png" % pl, "--w", "16", "--plane", pl, "--color", "281c24", "--fill", "e0b050")
    seq = [WORK / "tile.png"] * 3 + [WORK / "isotile.png"] * 3 + [WORK / ("c-%s.png" % p) for p in
                                                                    ("top", "top", "left", "left", "right", "right")]
    gif(seq, "iso.gif", k=6, ms=300, bg=(214, 208, 222, 255))

    # 19 tutorial card from a JSON spec (reuses section 1's flash frames)
    hit = ["slime.png"] + [p.relative_to(WORK).as_posix() for p in sorted((WORK / "flash").rglob("*.png"))]
    spec = {"title": "HIT FLASH", "subtitle": "swap, then *invert*", "size": [192, 128], "layout": "cols",
            "ms": 120, "footer": "made with pxw.py tutorial",
            "panels": [{"label": "IDLE", "art": "slime.png", "notes": ["Rest *pose*."]},
                       {"label": "HIT", "art": hit, "hold": {"0": 3}, "notes": ["No new *colours*."], "tag": "do"}]}
    (WORK / "card.json").write_text(json.dumps(spec))
    pxw("tutorial", "card.json", "card", "--name", "card", "--scale", "2")
    gif(gifframes(WORK / "card" / "card.gif"), "tutorial-card.gif", k=1, ms=120, pad=0)

    # 20 strike: attack timing (frames drawn here, pxw reads the phases and flags)
    sf = strike_frames()
    save(np.concatenate(sf, 1), "strike.png")
    print(pxw("strike", "strike.png", "--frame-width", "24", "--ms", "120,80,40,60,120,160"))
    gif([Image.fromarray(f) for f in sf], "strike-timing.gif", k=8, ms=[240, 160, 80, 120, 240, 320],
        bg=(214, 208, 222, 255))


def blank(w, h, bg=(0, 0, 0, 0)):
    a = np.zeros((h, w, 4), np.uint8)
    a[...] = bg
    return a


def pxw_any(*args):
    """Like pxw, but a loop's failed rest-frame gate (exit 1) is fine; only an error stops the build."""
    r = subprocess.run([sys.executable, str(PXW), *map(str, args)], cwd=WORK, capture_output=True, text=True)
    if r.returncode not in (0, 1) or '"error"' in r.stdout:
        sys.exit("pxw.py %s failed: %s %s" % (args[0], r.stdout, r.stderr))
    return r.stdout


def brief_gif(still, name, tracks, frames=12, regions=None, k=6, ms=100, bg=BG, extra=()):
    """Run a frames brief over a still drawn here and write its frames as a looping GIF."""
    save(still, name + ".png")
    h, w = still.shape[:2]
    regions = dict(regions or {})
    regions.setdefault("all", {"rects": [[0, 0, w, h]], "alpha": True})
    for t in tracks:
        t.setdefault("region", "all")
    (WORK / (name + ".json")).write_text(json.dumps({
        "id": name, "still": name + ".png", "motion": name, "regions": regions, "extraColours": list(extra),
        "animations": {"loop": {"frames": frames, "rest": "none", "focal": tracks[0]["region"], "tracks": tracks}}}))
    out = pxw_any("frames", name + ".json", "fx-" + name, "--root", WORK)
    fs = sorted((WORK / ("fx-" + name)).glob("*/f[0-9]*.png"))
    if not fs:
        sys.exit("no frames for " + name + ": " + out)
    gif(fs, name + ".gif", k=k, ms=ms, bg=bg)


def sword():
    """A 40x40 rune greatsword on a diagonal, cold steel with pale runes."""
    a = blank(40, 40)
    edge, face, dark, rune = [70, 78, 104], [150, 160, 190], [96, 104, 132], [176, 208, 255]
    gold, grip = [196, 170, 110], [92, 60, 44]
    for t in range(4, 30):
        x, y = t, 39 - t
        for d, c in ((-2, edge), (-1, face), (0, face), (1, dark), (2, edge)):
            if 0 <= y + d < 40:
                a[y + d, x] = c + [255]
        if t % 4 == 1 and t < 27:
            a[y, x] = rune + [255]
    for d in range(-3, 4):
        a[10 + d, 29 + d] = gold + [255]
    for t in range(31, 36):
        a[39 - t, t] = grip + [255]
    a[3, 36] = a[2, 37] = gold + [255]
    return a


def lamp():
    """A street lamp: post, dark housing and a glass pane that lights."""
    a = blank(24, 40)
    a[14:40, 11:13] = [60, 60, 72, 255]
    a[36:40, 8:16] = [60, 60, 72, 255]
    a[4:14, 7:17] = [40, 40, 52, 255]
    a[6:12, 9:15] = [120, 96, 56, 255]
    a[7:11, 10:14] = [160, 128, 70, 255]
    a[2:4, 9:15] = [40, 40, 52, 255]
    return a


def chimney():
    """A cottage roof with a chimney."""
    a = blank(40, 40)
    for y in range(22, 40):
        x0 = max(0, 20 - (y - 22) * 2)
        a[y, x0:40 - x0] = [150, 70, 60, 255] if y % 3 else [120, 54, 48, 255]
    a[12:26, 26:32] = [110, 104, 100, 255]
    a[12:14, 25:33] = [80, 76, 74, 255]
    return a


def lava():
    """A lava channel between dark rocks, painted in a five-step ramp."""
    a = blank(40, 24, (44, 34, 40, 255))
    ramp = [[120, 20, 10], [180, 50, 16], [230, 100, 30], [250, 170, 60], [255, 230, 140]]
    for y in range(6, 18):
        for x in range(40):
            a[y, x, :3] = ramp[(x + 2 * y + (x * y) % 3) // 3 % 5]
    a[5, :] = a[18, :] = [70, 56, 60, 255]
    return a


def banner():
    """A hanging banner on a rail, with a crest."""
    a = blank(32, 40)
    a[2:4, 4:28] = [120, 90, 50, 255]
    a[4:36, 8:24] = [150, 36, 48, 255]
    a[4:36, 8] = a[4:36, 23] = [110, 24, 36, 255]
    a[14:22, 13:19] = [220, 180, 70, 255]
    a[16:20, 15:17] = [150, 36, 48, 255]
    return a


def coils():
    """Two tesla posts with copper caps."""
    a = blank(48, 32)
    for x0 in (4, 38):
        a[10:32, x0 + 2:x0 + 4] = [70, 70, 84, 255]
        a[6:11, x0:x0 + 6] = [184, 110, 60, 255]
        a[28:32, x0 - 1:x0 + 7] = [50, 50, 62, 255]
    return a


def tank():
    """A glass tank in a dark frame, filled with green liquid."""
    a = blank(24, 36)
    a[2:34, 4:20] = [44, 44, 56, 255]
    a[4:32, 6:18] = [70, 170, 90, 255]
    a[4:32, 7] = [120, 210, 130, 255]
    return a


def street():
    """A night street with lit windows for rain to fall over."""
    a = blank(48, 32, (34, 38, 58, 255))
    a[22:, :] = [44, 44, 52, 255]
    for x0, h in ((2, 14), (14, 18), (30, 12)):
        a[22 - h:22, x0:x0 + 10] = [26, 26, 38, 255]
        for y in range(22 - h + 2, 21, 4):
            a[y:y + 2, x0 + 3:x0 + 5] = [200, 170, 90, 255]
    return a


FPS_MS = 50  # sections 32 on: 24-frame loops at 20 fps, so the motion reads smooth, not stepped


def ramp_of(c0, c1, n):
    """n colours from c0 to c1, opaque."""
    return [[int(c0[j] + (c1[j] - c0[j]) * q / (n - 1)) for j in range(3)] + [255] for q in range(n)]


def stars(a, n, seed, cols=((200, 200, 230), (120, 120, 160))):
    rnd = np.random.default_rng(seed)
    h, w = a.shape[:2]
    for _ in range(n):
        y, x = rnd.integers(0, h), rnd.integers(0, w)
        a[y, x, :3] = cols[rnd.integers(0, len(cols))]
    return a


def moon():
    """A 56x56 night sky with a 40 px cratered moon, lit flat with a soft rim (baked light would turn with it)."""
    a = stars(blank(56, 56, (14, 14, 28, 255)), 40, 3)
    yy, xx = np.mgrid[0:56, 0:56]
    d = np.hypot(xx - 27.5, yy - 27.5)
    disc = d <= 20
    rmp = ramp_of((96, 98, 120), (226, 224, 214), 5)
    a[disc] = rmp[3]
    rnd = np.random.default_rng(11)
    for _ in range(26):  # maria and craters: dark floor, light rim below-right
        cx, cy, r = rnd.uniform(10, 46), rnd.uniform(10, 46), rnd.uniform(1.2, 4.5)
        e = np.hypot(xx - cx, yy - cy)
        a[disc & (e <= r)] = rmp[1 if r > 3 else 2]
        a[disc & (e > r) & (e <= r + 1) & (xx + yy > cx + cy)] = rmp[4]
    a[(d > 20) & (d <= 21)] = [60, 62, 86, 255]  # outline outside the ball, so it does not turn
    return a


def crystal():
    """A 40x56 glowing violet crystal on a stone base."""
    a = blank(40, 56)
    rmp = ramp_of((60, 20, 110), (240, 190, 255), 6)
    for y in range(4, 46):
        hw = (y - 4) * 0.45 if y < 22 else (46 - y) * 0.42
        x0, x1 = int(20 - hw), int(20 + hw) + 1
        for x in range(x0, x1):
            a[y, x] = rmp[1 + min(4, int(4 * (x - x0) / max(1, x1 - x0)) if x < 20 else 4 - int(4 * (x - 20) / max(1, x1 - 20)))]
    a[46:52, 10:30] = [70, 66, 80, 255]
    a[46, 10:30] = [110, 104, 120, 255]
    return outline(a, [30, 12, 50, 255])


def river():
    """A 72x44 stream between grass banks, three rocks in the water."""
    a = blank(72, 44, (60, 120, 60, 255))
    a[:, :] = [70, 132, 64, 255]
    a[::5, ::7] = [90, 156, 76, 255]
    a[10:34, :] = [40, 92, 150, 255]
    a[12:32:4, :] = [52, 110, 168, 255]
    a[10, :] = a[33, :] = [96, 84, 60, 255]
    yy, xx = np.mgrid[0:44, 0:72]
    for cx, cy, r in ((22, 18, 4), (44, 26, 5), (60, 15, 3)):
        rk = ((xx - cx) / r) ** 2 + ((yy - cy) / (r * 0.8)) ** 2 <= 1
        a[rk] = [110, 108, 116, 255]
        a[rk & (xx < cx) & (yy < cy)] = [150, 148, 156, 255]
        a[rk & (xx > cx) & (yy > cy)] = [72, 70, 80, 255]
    return a


def hills_night():
    """A 64x56 stormy sky over dark hills."""
    a = blank(64, 56, (30, 32, 52, 255))
    a[:18] = [24, 26, 44, 255]
    for x in range(64):
        top = int(42 + 4 * np.sin(x / 9) + 2 * np.sin(x / 3.7))
        a[top:, x] = [22, 34, 30, 255]
        a[top, x] = [36, 52, 44, 255]
    return a


def village():
    """A 64x48 daytime village: sky, two houses, a tree, grass. Relit to night."""
    a = blank(64, 48, (120, 176, 230, 255))
    a[:10] = [104, 160, 222, 255]
    a[34:] = [96, 156, 70, 255]
    a[34] = [120, 180, 86, 255]
    for x0, w, roof in ((6, 18, (170, 70, 56)), (34, 22, (90, 90, 150))):
        a[22:34, x0:x0 + w] = [220, 200, 160, 255]
        a[22:34, x0 + w - 3:x0 + w] = [180, 160, 126, 255]
        for y in range(12, 22):
            q = (y - 12)
            a[y, max(0, x0 - 1 + 10 - q):x0 + w + 1 - 10 + q] = roof + (255,)
        a[26:30, x0 + 3:x0 + 6] = [250, 230, 140, 255]
        a[28:34, x0 + w // 2:x0 + w // 2 + 3] = [110, 70, 50, 255]
    a[8:12, 50:56] = [255, 240, 150, 255]  # sun
    a[24:34, 28:30] = [100, 70, 50, 255]
    yy, xx = np.mgrid[0:48, 0:64]
    a[((xx - 29) / 4.5) ** 2 + ((yy - 20) / 5) ** 2 <= 1] = [60, 120, 56, 255]
    return a


def float_pool():
    """A 48x64 crystal floating over still water; the reflection is drawn by mirror."""
    a = blank(48, 64, (20, 18, 36, 255))
    a[40:] = [16, 22, 40, 255]
    a[40] = [60, 70, 110, 255]
    c = crystal()[4:46, 8:32]
    on = c[..., 3] > 0
    a[:40] = stars(a[:40].copy(), 18, 5)
    a[2:44, 12:36][on] = c[on]
    return a


def factory():
    """A 72x56 dusk skyline with a smokestack."""
    a = blank(72, 56, (226, 150, 120, 255))
    for y in range(56):
        a[y, :, :3] = [int(120 + 100 * y / 56), int(100 + 50 * y / 56), int(150 - 30 * y / 56)]
    a[40:] = [50, 44, 56, 255]
    a[30:40, 4:30] = [60, 52, 64, 255]
    for x0 in range(4, 30, 6):
        for y in range(26, 30):
            a[y, x0 + (30 - y):x0 + 6] = [60, 52, 64, 255]
    a[14:40, 40:46] = [80, 70, 76, 255]
    a[14:16, 39:47] = [110, 96, 100, 255]
    a[33:36, 8:12] = a[33:36, 18:22] = [250, 210, 120, 255]
    return a


def forest():
    """A 56x56 night forest with tree silhouettes for bokeh to rise in front of."""
    a = blank(56, 56, (16, 22, 34, 255))
    for y in range(56):
        a[y, :, :3] = [int(14 + 20 * y / 56), int(20 + 18 * y / 56), int(40 - 10 * y / 56)]
    for cx, top in ((8, 10), (24, 6), (40, 12), (52, 8)):
        for y in range(top, 56):
            hw = (y - top) * 0.35 + 1
            a[y, int(max(0, cx - hw)):int(min(56, cx + hw))] = [10, 16, 24, 255]
    return a


def wheat():
    """A 80x40 wheat field under a sky: each stalk a column, ears near the top."""
    a = blank(80, 40, (130, 180, 230, 255))
    a[:8] = [116, 168, 224, 255]
    a[30:] = [150, 110, 60, 255]
    rnd = np.random.default_rng(4)
    gold = ramp_of((150, 104, 40), (250, 214, 120), 4)
    for x in range(80):
        top = 14 + int(rnd.integers(0, 5))
        a[top:30, x] = gold[1 + x % 2]
        a[top:top + 4, x] = gold[3 if x % 3 else 2]
    return a


def neon_city():
    """A night street of dark blocks hung with neon signs: the scene neonrain mirrors into its pool."""
    h, w = 52, 96
    a = np.zeros((h, w, 4), np.uint8)
    a[:] = [14, 12, 28, 255]
    for y in range(34):  # sky fades to a violet haze at the skyline
        t = y / 33
        a[y, :, :3] = [int(14 + 22 * t), int(12 + 6 * t), int(28 + 26 * t)]
    for x0, x1, top, c in ((0, 18, 8, (26, 22, 40)), (18, 34, 16, (32, 26, 48)), (34, 52, 4, (24, 20, 38)),
                           (52, 66, 12, (30, 24, 44)), (66, 82, 6, (26, 22, 42)), (82, 96, 14, (32, 26, 48))):
        a[top:34, x0:x1, :3] = c
        for yy in range(top + 3, 32, 4):  # dim windows
            for xx in range(x0 + 2, x1 - 2, 4):
                if (xx * 7 + yy * 3) % 5 == 0:
                    a[yy, xx, :3] = (60, 54, 86)
    signs = [((10, 4, 13, 14), (255, 60, 170)), ((20, 22, 30, 24), (60, 230, 255)), ((37, 10, 49, 12), (255, 200, 60)),
             ((55, 18, 57, 28), (120, 255, 120)), ((69, 10, 79, 13), (190, 90, 255)), ((85, 20, 93, 22), (255, 110, 60))]
    for (x0, y0, x1, y1), c in signs:
        a[y0:y1, x0:x1, :3] = c
    a[34:, :, :3] = (10, 10, 20)  # wet street: neonrain fills it with the mirrored signs
    return a


def main4():
    n = 24
    loop = [i / n for i in range(n)]
    tri = [min(i, n - i) / (n / 2) for i in range(n)]
    # 32 spin: a moon turns on its axis
    yy, xx = np.mgrid[0:56, 0:56]
    Image.fromarray(np.where(np.hypot(xx - 27.5, yy - 27.5) <= 20, 255, 0).astype(np.uint8), "L").save(
        WORK / "moon-mask.png")
    brief_gif(moon(), "moon-spin", [{"effect": "spin", "region": "ball", "turns": 1, "curve": [i / 48 for i in range(48)]}],
              frames=48, regions={"ball": {"maskImage": "moon-mask.png"}}, k=10, ms=60)
    # 33 flow: lava-lamp light inside a crystal
    brief_gif(crystal(), "crystal-flow", [{"effect": "flow", "region": "gem", "scale": 6, "speed": 1, "seed": 2,
              "curve": loop, "loop": n}], frames=n, regions={"gem": {"rects": [[0, 4, 40, 46]], "alpha": True}},
              k=10, ms=FPS_MS, bg=(18, 14, 28, 255))
    # 34 foam: rapids round three rocks
    brief_gif(river(), "rapids-foam", [{"effect": "foam", "region": "water", "rocks": "rocks", "dir": [1, 0],
              "streak": [0, 1], "count": 18, "dash": 4, "collar": 2, "loop": n, "seed": 3,
              "colours": [[236, 244, 250], [170, 206, 232]]}], frames=n,
              regions={"water": {"rects": [[0, 11, 72, 33]]}, "rocks": {"rects": [[17, 13, 27, 23], [38, 21, 50, 31],
                                                                                    [56, 12, 64, 18]]}},
              k=8, ms=FPS_MS, extra=[[236, 244, 250], [170, 206, 232]])
    # 35 bolt: lightning over hills
    on = [0] * n
    for i in (4, 5, 15):
        on[i] = 1
    hn = hills_night()
    Image.fromarray(np.where((hn[..., :3] == [22, 34, 30]).all(-1) | (hn[..., :3] == [36, 52, 44]).all(-1), 0, 255)
                    .astype(np.uint8), "L").save(WORK / "sky-mask.png")
    brief_gif(hn, "lightning", [{"effect": "bolt", "region": "sky", "top": [30, 0], "ground": 42,
              "jag": 2, "step": 3, "branches": 2, "colour": [240, 244, 255], "flash": [150, 160, 210],
              "strength": 0.35, "strikes": [4, 5, 15], "seed": 4, "curve": on}], frames=n,
              regions={"sky": {"maskImage": "sky-mask.png"}}, k=8, ms=FPS_MS,
              extra=[[240, 244, 255], [70, 76, 120], [104, 112, 170], [56, 80, 90]])
    # 36 dissolve: the heroine dissolves and comes back
    w = np.zeros((56, 40, 4), np.uint8)
    w[4:52, 4:36] = outline(woman())
    brief_gif(w, "dissolve", [{"effect": "dissolve", "region": "her", "cell": 1, "seed": 6, "curve": tri}],
              frames=n, regions={"her": {"rects": [[0, 0, 40, 56]], "alpha": True}}, k=10, ms=FPS_MS)
    # 37 wipe: a block transition across the village
    cw = [min(1, max(0, (i - 2) / 8)) if i < 12 else max(0, 1 - (i - 14) / 8) for i in range(n)]
    brief_gif(village(), "block-wipe", [{"effect": "wipe", "region": "all", "colour": [20, 18, 30], "dir": "right",
              "steps": 6, "curve": cw}], frames=n, k=8, ms=FPS_MS, extra=[[20, 18, 30]])
    # 38 relight: day to night and back in stepped swaps
    brief_gif(village(), "day-to-night", [{"effect": "relight", "region": "all", "steps": 4, "dark": 0.55,
              "tint": [30, 40, 100], "tintStrength": 0.3, "map": [[[250, 230, 140], [255, 214, 110]]],
              "curve": tri}], frames=n, k=8, ms=80)
    # 39 glint scan + mirror shimmer: a floating crystal over water
    brief_gif(float_pool(), "scan-reflect", [
        {"effect": "glint", "region": "gem", "scan": True, "hot": [255, 240, 255], "width": 2, "curve": loop},
        {"effect": "mirror", "region": "water", "axis": 40, "dim": 0.45, "shimmer": 1, "wave": 5, "loop": n}],
        frames=n, regions={"gem": {"rects": [[12, 2, 36, 44]], "alpha": True},
                           "water": {"rects": [[0, 41, 48, 64]]}}, k=8, ms=FPS_MS)
    # 40 billow along a bent plume
    brief_gif(factory(), "smoke-billow", [{"effect": "billow", "region": "all", "spine": [[43, 13], [46, 6], [56, 2],
              [70, 0]], "widen": 1.6, "speed": 1, "clumps": 7, "r0": 2.2, "grow": 0.5, "light": [-0.6, -0.8],
              "loop": n, "seed": 2, "colours": [[236, 226, 226], [186, 176, 184], [130, 120, 136], [96, 88, 104]]}],
              frames=n, k=8, ms=FPS_MS, extra=[[236, 226, 226], [186, 176, 184], [130, 120, 136], [96, 88, 104]])
    # 41 stipple: a spirit made of dots
    sp = blank(40, 56, (12, 14, 26, 255))
    sil = np.zeros((56, 40), np.uint8)
    sil[4:52, 4:36] = np.where(outline(woman())[..., 3] > 0, 255, 0)
    Image.fromarray(sil, "L").save(WORK / "spirit-mask.png")
    brief_gif(sp, "stipple-spirit", [{"effect": "stipple", "region": "spirit", "density": 0.45, "loop": n, "seed": 1,
              "colours": [[120, 230, 255], [60, 150, 220], [200, 250, 255]]}], frames=n,
              regions={"spirit": {"maskImage": "spirit-mask.png"}}, k=10, ms=FPS_MS,
              extra=[[120, 230, 255], [60, 150, 220], [200, 250, 255]])
    # 42 bokeh in a night forest
    brief_gif(forest(), "bokeh", [{"effect": "bokeh", "region": "all", "count": 12, "maxR": 4, "rings": 0.4,
              "speeds": 2, "loop": n, "seed": 8, "colours": [[255, 214, 120], [255, 150, 90], [200, 120, 200]]}],
              frames=n, k=10, ms=FPS_MS, extra=[[255, 214, 120], [255, 150, 90], [200, 120, 200]])
    # 43 sway: wind through wheat
    brief_gif(wheat(), "wheat-sway", [{"effect": "sway", "region": "field", "amp": 2, "wavelength": 40,
              "power": 1.5, "root": "bottom", "loop": n}], frames=n,
              regions={"field": {"rects": [[0, 12, 80, 30]]}}, k=7, ms=FPS_MS)
    # 44 snow with a wobble
    pxw_any("snow", "snow-wob", "--bg", "street.png", "--light", "43,8,40,40,8", "--flakes", "160", "--wobble", "1")
    gif(gifframes(next((WORK / "snow-wob").rglob("*.gif"))), "snow-wobble.gif", k=1, ms=FPS_MS + 10, pad=0)
    # 45 glitch with an RGB split
    pxw_any("glitch", "woman.png", "gl-split", "--split", "1", "--frames", "16", "--amount", "3", "--seed", "2", "--name", "woman")
    gif(sheet(WORK / "gl-split" / "woman.json") + [WORK / "woman.png"] * 8, "glitch-split.gif", k=10, ms=FPS_MS + 10)
    # 46 neonrain: multicolour rain into a pool that mirrors the signs (1.39)
    save(neon_city(), "neon-city.png")
    pxw_any("neonrain", "neonrain", "--bg", "neon-city.png", "--floor", "34", "--drops", "100", "--depth", "1",
            "--seed", "3", "--scale", "1")
    gif(gifframes(WORK / "neonrain" / "loop.gif"), "neon-rain.gif", k=6, ms=60, pad=0)


def main3():
    # 21 twinkle: rain-drop sparkle round a blade
    brief_gif(sword(), "twinkle", [{"effect": "twinkle", "box": [2, 2, 38, 38], "count": 14, "life": 6,
              "loop": 12, "fall": 0.5, "slant": -0.25, "seed": 7, "colours": [[200, 222, 255], [96, 120, 176]]}],
              k=8, bg=(18, 18, 26, 255))
    # 22 pulse + brighten: a lamp lights its housing and post
    cv = [0, 0.3, 0.7, 1, 1, 1, 0.8, 1, 1, 0.6, 0.3, 0]
    brief_gif(lamp(), "lamp-glow", [
        {"effect": "brighten", "region": "metal", "gain": 0.9, "hotspot": [12, 9], "radius": 14, "floor": 0.1,
         "curve": cv},
        {"effect": "pulse", "region": "glass", "hot": [255, 240, 190], "strength": 1.0, "curve": cv}],
        regions={"glass": {"rects": [[9, 6, 15, 12]]}, "metal": {"rects": [[0, 0, 24, 40]]}}, k=8, bg=(24, 24, 40, 255),
        extra=[[255, 244, 200], [255, 214, 130], [210, 160, 90], [140, 116, 90], [100, 92, 96]])
    # 23 sparks: a forge throws sparks that bounce on the floor
    anvil = blank(40, 32)
    anvil[22:24, 8:30] = [80, 80, 92, 255]
    anvil[24:30, 14:24] = [60, 60, 72, 255]
    anvil[30:32, 10:28] = [60, 60, 72, 255]
    anvil[20:22, 16:22] = [230, 140, 60, 255]
    brief_gif(anvil, "sparks", [{"effect": "sparks", "source": [17, 19, 21, 20], "bornFrames": [0, 1, 2, 6, 7],
              "colours": [[255, 240, 180], [255, 170, 60], [200, 80, 30]], "count": 18, "vy": [-2.4, -1.0],
              "floor": 31, "bounce": 0.45, "seed": 5}], k=8)
    # 24 puffs: chimney smoke
    brief_gif(chimney(), "puffs", [{"effect": "puffs", "source": [29, 11], "bornFrames": [0, 3, 6, 9],
              "colours": [[200, 200, 210], [150, 150, 164]], "life": 9, "vx": [0.2, 0.6], "r0": 1.5, "grow": 0.35,
              "seed": 3}], k=8, bg=(120, 150, 190, 255))
    # 25 cycle: lava flows by stepping each pixel along its ramp
    brief_gif(lava(), "lava-cycle", [{"effect": "cycle", "region": "flow", "ramp": "auto", "steps": 5,
              "curve": [i / 10 for i in range(10)]}], frames=10, regions={"flow": {"rects": [[0, 6, 40, 18]]}}, k=8)
    # 26 bend: a banner sways from its rail
    brief_gif(banner(), "banner-bend", [{"effect": "bend", "part": "cloth", "amp": 2, "power": 1.5,
              "curve": [0, 0.5, 0.9, 1, 0.9, 0.5, 0, -0.5, -0.9, -1, -0.9, -0.5]}],
              regions={"cloth": {"rects": [[8, 4, 24, 36]]}}, k=8, bg=(70, 80, 100, 255))
    # 27 arc: electricity between two posts
    brief_gif(coils(), "arc", [{"effect": "arc", "paths": [[9, 8, 38, 8]],
              "colours": [[230, 240, 255], [120, 150, 255]], "jag": 2.5, "seed": 2,
              "curve": [1, 1, 0, 1, 1, 1, 0, 0, 1, 1]}], frames=10, k=8, bg=(18, 18, 30, 255))
    # 28 fill: a tank's level rises
    brief_gif(tank(), "fill", [{"effect": "fill", "region": "liquid", "hot": [200, 255, 200],
              "curve": [i / 11 for i in range(12)]}], regions={"liquid": {"rects": [[6, 4, 18, 32]]}},
              k=8, bg=(214, 208, 222, 255))
    # 29 glint: a highlight sweeps along the blade
    brief_gif(sword(), "glint", [{"effect": "glint", "region": "blade", "hot": [240, 246, 255], "width": 3,
              "slope": -1, "curve": [0, 0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1, 1, 1, 1]}],
              regions={"blade": {"rects": [[4, 8, 31, 38]]}}, k=8, bg=(18, 18, 26, 255))
    # 30 rain over a night street
    save(street(), "street.png")
    pxw_any("rain", "rain", "--bg", "street.png", "--size", "48x32", "--adapt")
    gif(gifframes(WORK / "rain" / "loop.gif"), "rain.gif", k=6, ms=100, pad=0)


def main():
    # Overwrite in place: the catalog also holds GIFs made elsewhere (snow.gif), so never clear the folder.
    # 1 hit flash
    save(slime(), "slime.png")
    pxw("flash", "slime.png", "flash", "--red")
    fl = sorted(p for p in (WORK / "flash").rglob("*.png"))
    s = Image.open(WORK / "slime.png")
    seq = [s] * 4 + [Image.open(fl[0])] + [s] + [Image.open(fl[-1])] + [s] * 3
    gif(seq, "hit-flash.gif", k=10, ms=[200, 200, 200, 200, 60, 60, 60, 200, 200, 200])

    # 2 shine sweep
    save(gem(), "gem.png")
    pxw("shine", "gem.png", "shine", "--frames", "6", "--width", "2", "--flash", "--name", "gem")
    gif(sheet(WORK / "shine" / "gem.json") + [WORK / "gem.png"] * 6, "shine-sweep.gif", k=10, ms=70)

    # 3 glitch
    save(woman(), "woman.png")
    pxw("glitch", "woman.png", "glitch", "--frames", "10", "--amount", "4", "--seed", "4", "--name", "woman")
    gif(sheet(WORK / "glitch" / "woman.json") + [WORK / "woman.png"] * 6, "glitch.gif", k=8, ms=70)

    # 4 idle breathe
    pxw("idle-breathe", "woman.png", "idle", "--frames", "8", "--neck-row", "16", "--chest-row", "21",
        "--hip-row", "28", "--name", "woman")
    gif(frames_in(WORK / "idle", "woman"), "idle-breathe.gif", k=8, ms=140)

    # 5 sprite stack turn
    save(crate_slices(), "house.png")
    pxw("stack", "house.png", "stack.png", "--angles", "48", "--count", str(crate_slices().shape[0] // 36), "--squash", "0.75",
        "--outline", "281c24", "--gif", "stack-raw.gif", "--ms", "90")
    raw = Image.open(WORK / "stack-raw.gif")
    fr = []
    try:
        while True:
            fr.append(raw.convert("RGBA").copy())
            raw.seek(raw.tell() + 1)
    except EOFError:
        pass
    gif(fr, "sprite-stack.gif", k=4, ms=60)

    # 6 parallax loop with a walking woman on top
    ls = layers()
    walk = [woman(*p) for p in ((-2, 2, 0), (0, 0, 1), (2, -2, 0), (0, 0, 1))]
    save(np.concatenate(walk, 1), "walk.png")
    pxw("parallax", *[p.name for p in ls], "par", "--width", "192", "--height", "96", "--speeds", "0,1,2,4",
        "--overlay", "walk.png:4", "--delay", "70", "--scale", "1")
    pg = WORK / "par" / "loop.gif"
    raw = Image.open(pg)
    fr = []
    try:
        while True:
            fr.append(raw.convert("RGBA").copy())
            raw.seek(raw.tell() + 1)
    except EOFError:
        pass
    gif(fr, "parallax.gif", k=3, ms=70, pad=0)

    # 7 RotSprite spin, no new colours
    m = np.zeros((32, 32, 4), np.uint8)
    m[6:26, 6:26] = mushroom()  # room to turn: rotate keeps the canvas size
    save(m, "mush.png")
    spin = []
    for d in range(0, 360, 20):
        pxw("rotate", "mush.png", "r%03d.png" % d, "--deg", d)
        spin.append(WORK / ("r%03d.png" % d))
    gif(spin, "rotsprite-spin.gif", k=8, ms=70, bg=(214, 208, 222, 255))

    # 8 normal map + orbiting light
    pxw("normals", "mush.png", "nrm", "--name", "mush")
    nm = next(p for p in (WORK / "nrm").rglob("*.png") if "relit" not in p.stem)
    gif(lit(nm, WORK / "mush.png"), "normal-map-light.gif", k=8, ms=70, bg=(14, 14, 20, 255))

    # 9 palette swaps: same sprite, four palettes
    pals = [("woman.png", None)]
    pxw("palette", "woman.png", "w-pico.png", "--palette", "pico-8")
    pxw("palette", "woman.png", "w-gb.png", "--palette", "gameboy")
    pxw("swap", "woman.png", "w-dark.png", "--step", "-1")
    pxw("swap", "woman.png", "w-light.png", "--step", "+1")
    hues = []
    k = woman()
    for sh in (0.33, 0.66):  # hue rotate the dress only, a team-colour swap
        a = k.copy()
        for c in DRESS:
            cl = (a[..., :3] == c[:3]).all(-1)
            hh, ss, vv = colorsys.rgb_to_hsv(*(v / 255 for v in c[:3]))
            r, g, b = colorsys.hsv_to_rgb((hh + sh) % 1, ss, vv)
            a[cl] = [int(r * 255), int(g * 255), int(b * 255), 255]
        hues.append(save(a, "w-h%d.png" % int(sh * 100)))
    seq = [WORK / "woman.png", *hues, WORK / "w-pico.png", WORK / "w-gb.png", WORK / "w-dark.png",
           WORK / "w-light.png"]
    gif(seq, "palette-swaps.gif", k=8, ms=500)

    # 10 model GIF -> clean pixel animation (before | after)
    before = model_gif()
    pxw("anim", "model.gif", "anim", "--name", "fire", "--key", "magenta", "--colours", "4", "--scale", "5")
    after = sheet(next((WORK / "anim").rglob("fire*.json")))
    combo = []
    for i, b in enumerate(before):
        a = after[i % len(after)]
        a = a.resize((a.width * 5, a.height * 5), Image.NEAREST)
        c = Image.new("RGBA", (b.width + 12 + 108, 108), BG)
        c.alpha_composite(b, (0, 0))
        c.alpha_composite(a, (b.width + 12 + (108 - a.width) // 2, (108 - a.height) // 2))
        combo.append(c)
    gif(combo, "model-gif-cleanup.gif", k=2, ms=90, pad=4)

    main2()
    main3()
    main4()
    print("effects written to", HERE, "from", WORK)
    if "--keep" not in sys.argv:
        shutil.rmtree(WORK, ignore_errors=True)


if __name__ == "__main__":
    main()
