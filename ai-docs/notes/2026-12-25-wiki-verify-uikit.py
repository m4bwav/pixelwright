"""Draws the picture of the wiki recipe "One template, many skins": two interface sheets with one layout, whose parts stand a
little over their rectangles, cut by `uikit`, and one dialog put together from each kit.
    python ai-docs/notes/2026-12-25-wiki-verify-uikit.py <folder for the picture>
Run from the repository root; exits 1 when a part is cut into or the states of the button differ in size."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1])
PXW = Path("skills/pixelwright/scripts/pxw.py").resolve()
KIT = {"size": [128, 96], "parts": {
    "panel": {"rect": [4, 4, 48, 40], "margins": [8, 8, 8, 8]}, "button.normal": [60, 4, 40, 14], "button.hover": [60, 24, 40, 14],
    "button.pressed": [60, 44, 40, 14], "bar.frame": [4, 52, 48, 8], "bar.fill": [4, 66, 48, 8], "icon-coin": [106, 4, 16, 16],
    "icon-potion": [106, 26, 16, 16]}}


def sheet(ink, face, lit, dark, accent, studs):
    """Each part fills its rectangle; the skin with studs has them stand 2 px over the corners."""
    im = Image.new("RGBA", tuple(KIT["size"]), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for name, r in KIT["parts"].items():
        x, y, w, h = r["rect"] if isinstance(r, dict) else r
        box, inner = [x, y, x + w - 1, y + h - 1], [x + 2, y + 2, x + w - 3, y + h - 3]
        if name == "icon-coin":
            d.ellipse(box, fill=(240, 196, 70), outline=ink)
            d.rectangle([x + 7, y + 4, x + 8, y + 11], fill=(176, 120, 40))
        elif name == "icon-potion":
            d.ellipse([x + 1, y + 4, x + 14, y + 15], fill=accent, outline=ink)
            d.rectangle([x + 6, y, x + 9, y + 5], fill=(220, 226, 236), outline=ink)
        else:
            fill = {"button.hover": lit, "button.pressed": dark, "bar.frame": dark, "bar.fill": accent}.get(name, face)
            d.rectangle(box, fill=ink)
            d.rectangle(inner, fill=fill)
            d.line([x + 2, y + 2, x + w - 3, y + 2], fill=tuple(min(255, c + 34) for c in fill))
            if studs and name in ("panel", "button.hover"):
                for sx, sy in ((x - 2, y - 2), (x + w - 3, y - 2), (x - 2, y + h - 3), (x + w - 3, y + h - 3)):
                    d.rectangle([sx, sy, sx + 4, sy + 4], fill=accent, outline=ink)
    return im


def dialog(folder, kit):
    """A 112 x 72 window: the panel stretched by its margins, a bar, both icons and the button in its hover state."""
    part = lambda n: Image.open(folder / f"{n}.png").convert("RGBA")
    p = np.array(part("panel"))
    m = kit["panel"]["margins"]
    axis = lambda n, a, b, size: [*range(a), *[a + i % (n - a - b) for i in range(size - a - b)], *range(n - b, n)]
    im = Image.fromarray(p[np.ix_(axis(p.shape[0], m[1], m[3], 72), axis(p.shape[1], m[0], m[2], 112))])
    for n, at in (("icon-potion", (12, 12)), ("bar.frame", (34, 14)), ("icon-coin", (12, 34)), ("button.hover", (56, 48))):
        im.alpha_composite(part(n), tuple(v + o for v, o in zip(at, kit[n]["at"])))
    im.alpha_composite(part("bar.fill").crop((2, 2, 34, 6)), (36, 16))
    return im


SKINS = {"wood": sheet((44, 28, 24), (138, 92, 56), (176, 124, 74), (96, 62, 42), (196, 60, 52), True),
         "ice": sheet((22, 34, 62), (92, 142, 188), (140, 196, 226), (58, 92, 140), (96, 214, 196), False)}
bad, rows = 0, []
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "kit.json").write_text(json.dumps(KIT))
    for name, im in SKINS.items():
        im.save(d / f"{name}.png")
        p = subprocess.run([sys.executable, str(PXW), "uikit", f"{name}.png", "kit.json", name], cwd=d, capture_output=True, text=True)
        res = json.loads(p.stdout)
        kit = json.loads((d / name / "kit.json").read_text())["parts"]
        got = sum(int((np.array(Image.open(d / name / f"{n}.png"))[..., 3] > 0).sum()) for n in kit)
        want = int((np.array(im)[..., 3] > 0).sum())
        plain = sum(int((np.array(im.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])))[..., 3] > 0).sum())
                    for r in ((v["rect"] if isinstance(v, dict) else v) for v in KIT["parts"].values()))
        sizes = {tuple(kit[n]["canvas"]) for n in kit if n.startswith("button")}
        print(name, p.returncode, {k: res[k] for k in ("parts", "over", "states_look_alike", "will_smear")},
              f"pixels kept {got} of {want}, a plain cut {plain}", "button canvas", sizes)
        bad += got != want or len(sizes) > 1 or p.returncode
        rows.append((im, dialog(d / name, kit)))
Z = 4
board = Image.new("RGB", (Z * 128 + 16 + Z * 118, 2 * Z * 96 + 12), "white")
for i, (im, dia) in enumerate(rows):
    for pic, x in ((im, 0), (dia, Z * 128 + 16)):
        bg = Image.new("RGBA", pic.size if x == 0 else (118, 96), (34, 34, 46, 255))
        bg.alpha_composite(pic, (0, 0) if x == 0 else ((118 - pic.width) // 2, (96 - pic.height) // 2))
        board.paste(bg.resize((bg.width * Z, bg.height * Z), Image.NEAREST).convert("RGB"), (x, i * (Z * 96 + 12)))
board.save(OUT / "uikit.png")
sys.exit(bad > 0)
