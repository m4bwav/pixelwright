"""Draws the picture of the wiki recipe "Rescue a blurred or compressed enlargement" for plain drawings: four sprites of a
few big shapes, enlarged smoothly and saved as JPEG, and what `snap` makes of them.
    python ai-docs/notes/2026-12-25-wiki-verify-plain-enlarged.py <folder for the picture> [other pxw.py]
Run from the repository root; exits 1 when fewer than 14 of the 16 enlargements come back at the right size."""
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1])
PXW = Path(sys.argv[2] if len(sys.argv) > 2 else "skills/pixelwright/scripts/pxw.py").resolve()
SKY, INK = (92, 148, 196), (26, 20, 38)


def canvas(w, h):
    im = Image.new("RGB", (w, h), SKY)
    return im, ImageDraw.Draw(im)


def ghost():
    im, d = canvas(32, 36)
    d.ellipse([4, 2, 27, 26], fill=(226, 232, 246))
    d.rectangle([4, 14, 27, 31], fill=(226, 232, 246))
    for x in (4, 12, 20):
        d.polygon([(x, 32), (x + 4, 27), (x + 7, 32)], fill=SKY)
    d.rectangle([22, 12, 27, 28], fill=(178, 188, 220))
    d.rectangle([10, 11, 12, 16], fill=INK)
    d.rectangle([18, 11, 20, 16], fill=INK)
    return im


def boat():
    im, d = canvas(44, 40)
    d.rectangle([0, 32, 43, 39], fill=(44, 88, 150))
    d.polygon([(5, 27), (38, 27), (32, 35), (11, 35)], fill=(150, 84, 48))
    d.rectangle([20, 4, 21, 27], fill=(96, 60, 44))
    d.polygon([(23, 6), (23, 23), (36, 23)], fill=(244, 238, 220))
    d.polygon([(18, 9), (18, 23), (8, 23)], fill=(222, 92, 72))
    return im


def tree():
    im, d = canvas(36, 44)
    d.rectangle([0, 38, 35, 43], fill=(96, 160, 84))
    d.rectangle([15, 26, 20, 39], fill=(120, 76, 48))
    d.ellipse([4, 3, 31, 29], fill=(52, 122, 70))
    d.ellipse([8, 6, 21, 17], fill=(98, 170, 88))
    d.rectangle([24, 19, 26, 21], fill=(216, 60, 60))
    d.rectangle([12, 21, 14, 23], fill=(216, 60, 60))
    return im


def mug():
    im, d = canvas(36, 32)
    d.rectangle([24, 11, 32, 23], fill=(236, 226, 206))
    d.rectangle([26, 14, 29, 20], fill=SKY)
    d.rectangle([6, 6, 25, 27], fill=(236, 226, 206))
    d.rectangle([8, 7, 23, 9], fill=(110, 66, 44))
    d.rectangle([6, 14, 25, 19], fill=(206, 72, 66))
    return im


good, x = 0, 8
sheet = Image.new("RGB", (8 + sum(6 * w + 8 for w in (32, 44, 36, 36)), 2 * 272 + 8), "white")
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    for f in (ghost, boat, tree, mug):
        im, row = f(), []
        for s in (4.4, 6.4, 7.3, 9.3):
            im.resize((round(im.width * s), round(im.height * s)), Image.BILINEAR).save(d / "in.jpg", quality=70)
            p = subprocess.run([sys.executable, str(PXW), "snap", "in.jpg", "out.png"], cwd=d, capture_output=True, text=True)
            res = json.loads(p.stdout)
            row.append(res["native"])
            good += res["native"] == list(im.size)
            if s == 6.4:
                for k, name in enumerate(("in.jpg", "out.png")):
                    pic = Image.open(d / name).convert("RGB")
                    sheet.paste(pic.resize((im.width * 6, im.height * 6), Image.NEAREST if k else Image.BILINEAR), (x, 8 + 272 * k))
        x += 6 * im.width + 8
        print(f"{f.__name__:6} {list(im.size)} -> {row}")
sheet.save(OUT / "snap-plain.png")
print("right size:", good, "of 16")
sys.exit(good < 14)
