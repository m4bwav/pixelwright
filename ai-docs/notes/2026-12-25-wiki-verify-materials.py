"""Draws the picture of the wiki recipe "What glows and what shines": a guard with a steel helmet and a lantern, by day, in a dark
room with the normal map alone, and with the materials; beside them the two maps.
    python ai-docs/notes/2026-12-25-wiki-verify-materials.py <folder for the picture>
Run from the repository root; exits 1 when the flame is not lit in the dark, the shirt glows, or the steel catches no light."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1])
PXW = Path("skills/pixelwright/scripts/pxw.py").resolve()
FLAME, STEEL = ["fff0a8", "f8b84a"], ["6c7488", "9aa4b8", "ccd6e4"]
MATERIALS = {"flame": {"colours": FLAME, "glow": 1, "box": [30, 20, 12, 14]}, "steel": {"colours": STEEL, "rough": 0.35, "metal": 1}}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def guard():
    im = Image.new("RGBA", (46, 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 38, 16, 47], fill=(58, 48, 66))
    d.rectangle([20, 38, 24, 47], fill=(58, 48, 66))
    d.rectangle([9, 23, 27, 38], fill=(60, 92, 120))  # shirt, with a trim in the colour of the flame
    d.rectangle([9, 23, 13, 38], fill=(82, 122, 150))
    d.rectangle([9, 36, 27, 37], fill=rgb(FLAME[1]))
    d.rectangle([26, 25, 35, 28], fill=(60, 92, 120))
    d.rectangle([33, 25, 35, 28], fill=(224, 168, 130))
    d.rectangle([12, 13, 24, 22], fill=(224, 168, 130))
    d.rectangle([20, 13, 24, 22], fill=(190, 130, 100))
    for x in (15, 21):
        d.rectangle([x, 16, x, 17], fill=(40, 28, 40))
    d.pieslice([9, 3, 27, 23], 180, 360, fill=rgb(STEEL[1]))
    d.pieslice([10, 4, 19, 20], 180, 300, fill=rgb(STEEL[2]))
    d.rectangle([24, 9, 27, 13], fill=rgb(STEEL[0]))
    d.rectangle([8, 12, 28, 13], fill=rgb(STEEL[0]))
    d.rectangle([33, 19, 38, 20], fill=(74, 56, 48))
    d.rectangle([31, 21, 40, 32], fill=(74, 56, 48))
    d.rectangle([33, 23, 38, 30], fill=rgb(FLAME[1]))
    d.rectangle([34, 24, 37, 28], fill=rgb(FLAME[0]))
    return np.array(im)


with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    a = guard()
    Image.fromarray(a).save(t / "guard.png")
    (t / "materials.json").write_text(json.dumps(MATERIALS), encoding="utf-8")
    p = subprocess.run([sys.executable, str(PXW), "normals", "guard.png", "out", "--materials", "materials.json", "--relit", "--zoom", "1"],
                       cwd=t, capture_output=True, text=True)
    res = json.loads(p.stdout)
    print(p.returncode, res["materials"], "no material:", res["no_material_px"])
    dark, m, e = (np.array(Image.open(t / f"out/guard_{k}.png").convert("RGBA")) for k in ("dark", "m", "e"))
w = a.shape[1]
night, lit = dark[:, w:2 * w], dark[:, 2 * w:]
is_ = lambda cols: np.any([(a[..., :3] == rgb(c)).all(-1) for c in cols], 0)
flame, trim, steel = is_(FLAME), is_(FLAME), is_(STEEL)
flame[:, :30], trim[:, 30:] = False, False
good = (lit[flame] == a[flame]).all() and (lit[trim] == night[trim]).all() and lit[steel][:, :3].max() > 1.5 * night[steel][:, :3].max()
print("flame", night[flame][:, :3].mean().round(), "to", lit[flame][:, :3].mean().round(), "brightest steel", night[steel][:, :3].max(), "to",
      lit[steel][:, :3].max())
sheet = Image.new("RGB", (5 * 184 + 4 * 8, 200), "white")
for i, (pic, bg) in enumerate(((a, (112, 128, 150)), (night, (16, 18, 30)), (lit, (16, 18, 30)), (m, (0, 0, 0)), (e, (0, 0, 0)))):
    im = Image.new("RGBA", (w, a.shape[0]), (*bg, 255))
    im.alpha_composite(Image.fromarray(pic))
    sheet.paste(im.convert("RGB").resize((184, 200), Image.NEAREST), (i * 192, 0))
sheet.save(OUT / "materials.png")
sys.exit(p.returncode or not good)
