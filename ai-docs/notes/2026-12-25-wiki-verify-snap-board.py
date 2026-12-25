"""Draws the fixtures of the wiki recipes "Rescue a blurred or compressed enlargement" and "Remove a painted
checkerboard", runs the commands on them and writes the pictures. Everything is drawn here in code.
    python ai-docs/notes/2026-12-25-wiki-verify-snap-board.py <wiki>/images/recipes
Run from the repository root; exits 1 when a command no longer does what the page says."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PXW = Path("skills/pixelwright/scripts/pxw.py").resolve()
OUT = Path(sys.argv[1])


def toad():
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (34, 24, 44, 255)
    d.ellipse([5, 6, 42, 32], fill=(198, 52, 62, 255), outline=ink)
    d.rectangle([4, 24, 43, 33], fill=(0, 0, 0, 0))
    d.rectangle([5, 21, 42, 24], fill=(150, 34, 66, 255))
    d.line([5, 25, 42, 25], fill=ink)
    d.line([5, 19, 5, 25], fill=ink); d.line([42, 19, 42, 25], fill=ink)
    d.arc([8, 8, 34, 26], 190, 280, fill=(242, 112, 98, 255))
    for x, y, r in ((14, 14, 3), (26, 11, 4), (35, 18, 2)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 238, 214, 255))
    d.rectangle([15, 26, 32, 42], fill=(236, 210, 172, 255), outline=ink)
    d.rectangle([28, 26, 31, 41], fill=(196, 158, 128, 255))
    d.rectangle([19, 31, 20, 34], fill=ink); d.rectangle([25, 31, 26, 34], fill=ink)
    d.line([21, 38, 24, 38], fill=(160, 70, 84, 255))
    return im


def run(d, *a):
    p = subprocess.run([sys.executable, str(PXW), *map(str, a)], cwd=d, capture_output=True, text=True)
    print("$ python pxw.py", *a, "->", p.returncode)
    return p.returncode, json.loads(p.stdout)


art = toad()
flat = Image.new("RGBA", art.size, (92, 148, 196, 255))
flat.alpha_composite(art)
bad = []
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    flat.convert("RGB").resize((307, 307), Image.BILINEAR).save(d / "blurry.jpg", "JPEG", quality=60)
    code, new = run(d, "snap", "blurry.jpg", "clean.png")
    _, old = run(d, "snap", "blurry.jpg", "old.png", "--detector", "coherence")
    print(new["native"], new.get("pitch_source"), "old:", old["native"])
    if new["native"] != [48, 48] or old["native"] == [48, 48]:
        bad.append("snap")
    s = Image.new("RGB", (620, 300), "white")
    s.paste(Image.open(d / "blurry.jpg").resize((300, 300), Image.NEAREST), (0, 0))
    s.paste(Image.open(d / "clean.png").convert("RGB").resize((288, 288), Image.NEAREST), (326, 6))
    s.save(OUT / "snap-rescue.png")
    big = art.resize((288, 288), Image.NEAREST)
    yy, xx = np.mgrid[0:288, 0:288]
    v = np.where((yy // 17 + xx // 17) % 2, 255, 191).astype(np.uint8)
    board = Image.fromarray(np.dstack([v, v, v])).convert("RGBA")
    board.alpha_composite(big)
    board = board.convert("RGB").filter(ImageFilter.GaussianBlur(0.6))
    board.save(d / "board.png")
    code, info = run(d, "bg", "board.png", "cut.png")
    cut = Image.open(d / "cut.png")
    a, b = np.array(cut)[..., 3] > 0, np.array(big)[..., 3] > 0
    share = (a & b).sum() / (a | b).sum()
    print(info.get("checkerboard"), "overlap", round(float(share), 3))
    run(d, "snap", "cut.png", "sprite.png")
    got = np.array(Image.open(d / "sprite.png").convert("RGBA"))
    true = np.array(art)
    seen = true[..., 3] > 0  # the blur moves a colour by a step or two
    step = np.abs(got.astype(int) - true)[seen].max()
    print("outline equal", np.array_equal(got[..., 3] > 0, seen), "largest colour step", step)
    if "checkerboard" not in info or not np.array_equal(got[..., 3] > 0, seen) or step > 8:
        bad.append("bg")
    s = Image.new("RGB", (620, 288), "white")
    s.paste(board, (0, 0))
    green = Image.new("RGBA", (288, 288), (70, 140, 110, 255))
    green.alpha_composite(Image.fromarray(got).resize((288, 288), Image.NEAREST))
    s.paste(green.convert("RGB"), (332, 0))
    s.save(OUT / "checkerboard-cut.png")
print("failed:", bad or "nothing")
sys.exit(bool(bad))
