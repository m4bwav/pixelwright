"""Rebuild the wiki Effects Catalog: twenty animated GIFs, every one drawn here in code and run through pxw.py.

Run from the repository root:
    python .github/make_effects.py ../pixelwright.wiki/images/effects
Needs numpy and Pillow. Writes GIF files into that folder, replacing the ones there.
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
from make_gallery import knight, mushroom  # noqa: E402  same sprites as the README gallery

HERE = Path(sys.argv[1] if len(sys.argv) > 1 else "effects").resolve()
HERE.mkdir(parents=True, exist_ok=True)
PXW = Path(__file__).resolve().parents[1] / "skills" / "pixelwright" / "scripts" / "pxw.py"
WORK = Path(tempfile.mkdtemp(prefix="pxw-effects-"))
BG = (30, 30, 42, 255)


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


def crate_slices(n=10):
    """Bottom-first slices of a little cottage for a sprite stack."""
    s = 14
    out = np.zeros((s * n, s, 4), np.uint8)
    for i in range(n):
        a = np.zeros((s, s, 4), np.uint8)
        if i < 6:  # walls
            a[2:12, 2:12] = [150, 96, 60, 255]
            a[3:11, 3:11] = [150, 96, 60, 255]  # solid wall: a lighter interior peeks out between offset slices
            a[2:12, 2:12][[0, -1], :] = [110, 66, 40, 255]
            a[2:12, 2:12][:, [0, -1]] = [110, 66, 40, 255]
            if 1 <= i <= 3:
                a[6:8, 2] = [90, 160, 230, 255]   # window
                a[11, 6:8] = [70, 40, 30, 255]    # door
        else:  # roof shrinking upward
            m = i - 6
            a[1 + m:13 - m, 1 + m:13 - m] = [180, 50, 50, 255]
            a[2 + m:12 - m, 2 + m:12 - m] = [220, 80, 70, 255]
        out[i * s:(i + 1) * s] = a
    return out


def layers(w=96, h=48):
    """Back-to-front parallax layers: sky, far hills, near hills, grass."""
    yy, xx = np.mgrid[0:h, 0:w]
    sky = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        t = y / h
        sky[y] = [int(40 + 60 * t), int(40 + 70 * t), int(100 + 80 * t), 255]
    sky[(xx * 7 + yy * 13) % 97 == 0] = [255, 250, 220, 255]
    sky = (sky // 16) * 16  # banded, few colours
    far = np.zeros((h, w, 4), np.uint8)
    top = (22 + 6 * np.sin(xx * 2 * np.pi / w * 2) + 3 * np.sin(xx * 2 * np.pi / w * 5)).astype(int)
    far[yy >= top] = [70, 80, 140, 255]
    near = np.zeros((h, w, 4), np.uint8)
    top2 = (32 + 5 * np.sin(xx * 2 * np.pi / w * 3 + 1)).astype(int)
    near[yy >= top2] = [40, 110, 80, 255]
    near[yy == top2] = [80, 160, 100, 255]
    ground = np.zeros((h, w, 4), np.uint8)
    ground[yy >= 42] = [60, 40, 30, 255]
    ground[yy == 42] = [110, 190, 80, 255]
    ground[(yy == 41) & (xx % 6 == 0)] = [110, 190, 80, 255]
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


def stick(pose):
    """A 16x24 stick walker: pose = (left foot dx, right foot dx, bob)."""
    lf, rf, bob = pose
    im = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y0 = 1 + bob
    d.ellipse((5, y0, 10, y0 + 5), fill=(236, 188, 148, 255), outline=(60, 40, 40, 255))
    d.rectangle((6, y0 + 6, 9, y0 + 13), fill=(200, 70, 60, 255))
    d.line((7, y0 + 14, 7 + lf, 23), fill=(56, 92, 168, 255), width=2)
    d.line((8, y0 + 14, 8 + rf, 23), fill=(36, 60, 120, 255), width=2)
    return np.asarray(im)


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
    """TOP, SIDE, FRONT, BACK of a little round tower, one row with gaps on white."""
    s = 16
    out = np.full((s, 4 * s + 3 * 4, 4), 255, np.uint8)
    yy, xx = np.mgrid[0:s, 0:s]
    top = np.full((s, s, 4), 255, np.uint8)
    top[np.hypot(xx - 7.5, yy - 7.5) <= 6.5] = [180, 70, 60, 255]
    top[np.hypot(xx - 7.5, yy - 7.5) <= 3] = [220, 110, 90, 255]
    side = np.full((s, s, 4), 255, np.uint8)
    side[6:16, 2:14] = [150, 140, 130, 255]
    side[6:16, [2, 13]] = [100, 90, 90, 255]
    side[9:12, 7:9] = [60, 60, 90, 255]
    for r in range(6):
        side[r, 1 + r:15 - r] = [180, 70, 60, 255]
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
    save(np.rot90(knight(), -1).copy(), "prone.png")
    pxw("breathe", "prone.png", "sleep", "--frames", "8", "--head", "right", "--name", "sleep")
    sl = frames_in(WORK / "sleep", "sleep") or sheet(next((WORK / "sleep").rglob("*.json")))
    gif(sl, "sleep-breathe.gif", k=8, ms=150, bg=(70, 70, 96, 255))

    # 12 cycle-mirror: half a walk into a full one
    half = [stick(p) for p in ((-3, 3, 0), (-1, 1, 1), (1, -1, 0), (3, -3, 1))]
    pxw("cycle-mirror", write_sheet(half, "half").name, "mirror", "--name", "walk", "--ms", "110")
    full = sheet(next((WORK / "mirror").rglob("walk*.json")))
    pair = []
    for i, f in enumerate(full):
        c = Image.new("RGBA", (16 * 2 + 6, 24), (0, 0, 0, 0))
        c.alpha_composite(Image.fromarray(half[i % len(half)]), (0, 0))
        c.alpha_composite(f, (22, 0))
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
    pxw("stack", "tower.png", "tstack.png", "--angles", "24", "--count", n, "--squash", "0.7",
        "--outline", "281c24", "--gif", "tower.gif", "--ms", "90")
    gif(gifframes(WORK / "tower.gif"), "carve-stack.gif", k=6, ms=90, bg=(214, 208, 222, 255))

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


def main():
    for p in HERE.glob("*.gif"):
        p.unlink()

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
    save(knight(), "knight.png")
    pxw("glitch", "knight.png", "glitch", "--frames", "10", "--amount", "3", "--seed", "4", "--name", "knight")
    gif(sheet(WORK / "glitch" / "knight.json") + [WORK / "knight.png"] * 6, "glitch.gif", k=8, ms=70)

    # 4 idle breathe
    pxw("idle-breathe", "knight.png", "idle", "--frames", "8", "--neck-row", "8", "--chest-row", "11",
        "--hip-row", "15", "--name", "knight")
    gif(frames_in(WORK / "idle", "knight"), "idle-breathe.gif", k=8, ms=140)

    # 5 sprite stack turn
    save(crate_slices(), "house.png")
    pxw("stack", "house.png", "stack.png", "--angles", "24", "--count", "10", "--squash", "0.75",
        "--outline", "281c24", "--gif", "stack-raw.gif", "--ms", "90")
    raw = Image.open(WORK / "stack-raw.gif")
    fr = []
    try:
        while True:
            fr.append(raw.convert("RGBA").copy())
            raw.seek(raw.tell() + 1)
    except EOFError:
        pass
    gif(fr, "sprite-stack.gif", k=6, ms=90)

    # 6 parallax loop with a walking knight on top
    ls = layers()
    walk = []
    kn = knight()
    for f in range(4):  # tiny bob + leg swap so the overlay reads as a walk
        a = np.zeros((25, 16, 4), np.uint8)
        a[1 - (f % 2):25 - (f % 2)] = kn
        if f % 2:
            a[17:25, 4:7], a[17:25, 9:12] = kn[16:24, 9:12], kn[16:24, 4:7]
        walk.append(a)
    save(np.concatenate(walk, 1), "walk.png")
    pxw("parallax", *[p.name for p in ls], "par", "--width", "96", "--height", "48", "--speeds", "0,1,2,4",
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
    gif(fr, "parallax.gif", k=5, ms=70, pad=0)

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
    pals = [("knight.png", None)]
    pxw("palette", "knight.png", "k-pico.png", "--palette", "pico-8")
    pxw("palette", "knight.png", "k-gb.png", "--palette", "gameboy")
    pxw("swap", "knight.png", "k-dark.png", "--step", "-1")
    pxw("swap", "knight.png", "k-light.png", "--step", "+1")
    hues = []
    k = knight()
    for sh in (0.33, 0.66):  # hue rotate the cloth only, a team-colour swap
        a = k.copy()
        cl = (a[..., 0] == 56) & (a[..., 1] == 92)
        r, g, b = colorsys.hsv_to_rgb((colorsys.rgb_to_hsv(56 / 255, 92 / 255, 168 / 255)[0] + sh) % 1, 0.67, 0.66)
        a[cl] = [int(r * 255), int(g * 255), int(b * 255), 255]
        hues.append(save(a, "k-h%d.png" % int(sh * 100)))
    seq = [WORK / "knight.png", *hues, WORK / "k-pico.png", WORK / "k-gb.png", WORK / "k-dark.png",
           WORK / "k-light.png"]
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
    print("effects written to", HERE, "from", WORK)
    if "--keep" not in sys.argv:
        shutil.rmtree(WORK, ignore_errors=True)


if __name__ == "__main__":
    main()
