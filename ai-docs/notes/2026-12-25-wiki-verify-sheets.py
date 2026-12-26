"""Draws the picture of the wiki recipe "Sheets of frames": four small animations at their own size and what two versions of
`snap` make of them. Then the same sheets enlarged 3 and 4 times, which have to come back at their size.
    python ai-docs/notes/2026-12-25-wiki-verify-sheets.py <folder for the picture> <older pxw.py> [pxw.py]
Run from the repository root; exits 1 when a sheet changes or an enlargement comes back at another size."""
import json, math, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1])
OLD, NEW = (Path(p).resolve() for p in (sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "skills/pixelwright/scripts/pxw.py"))


def strip(draw, cell, frames=6):
    im = Image.new("RGBA", (cell * frames, cell))
    for k in range(frames):
        one = Image.new("RGBA", (cell, cell))
        draw(ImageDraw.Draw(one), k)
        im.paste(one, (k * cell, 0))
    return im


def slime(d, k):
    s = (0, 1, 2, 2, 1, 0)[k]
    d.pieslice([3 - s, 9 + 2 * s, 28 + s, 44 - 2 * s], 180, 360, fill=(74, 168, 92))
    d.pieslice([6 - s, 11 + 2 * s, 18, 38 - 2 * s], 180, 360, fill=(130, 212, 120))
    d.rectangle([12, 18 + s, 14, 21 + s], fill=(24, 52, 40))
    d.rectangle([20, 18 + s, 22, 21 + s], fill=(24, 52, 40))


def heart(d, k):
    y = (4, 4, 5, 6, 6, 5)[k]
    d.ellipse([3, y, 13, y + 10], fill=(206, 58, 78))
    d.ellipse([10, y, 20, y + 10], fill=(206, 58, 78))
    d.polygon([(3, y + 7), (20, y + 7), (12, y + 16)], fill=(206, 58, 78))
    d.rectangle([6, y + 3, 8, y + 5], fill=(250, 178, 186))


def flag(d, k):
    d.rectangle([6, 3, 8, 44], fill=(122, 88, 62))
    wave = [round(2 * math.sin((x + 8 * k) * math.pi / 24)) for x in range(30)]
    for x, w in enumerate(wave):
        d.line([9 + x, 6 + w, 9 + x, 24 + w], fill=(66, 98, 178) if x < 15 else (52, 78, 150))


def gem(d, k):
    y = (6, 5, 4, 4, 5, 6)[k]
    d.polygon([(8, y), (31, y), (37, y + 9), (20, y + 28), (2, y + 9)], fill=(70, 150, 200))
    d.polygon([(8, y), (14, y + 9), (20, y + 28), (2, y + 9)], fill=(128, 206, 232))
    d.polygon([(31, y), (25, y + 9), (20, y + 28), (37, y + 9)], fill=(44, 104, 168))


def snap(pxw, im):
    with tempfile.TemporaryDirectory() as d:
        im.save(Path(d) / "in.png")
        p = subprocess.run([sys.executable, str(pxw), "snap", "in.png", "out.png"], cwd=d, capture_output=True, text=True)
        return json.loads(p.stdout), Image.open(Path(d) / "out.png").convert("RGBA")


bad, y = 0, 8
page = Image.new("RGB", (8 + 3 * (6 * 48 * 2 + 8), 8 + 2 * (32 + 24 + 48 + 40) + 32), "white")
for f, cell in ((slime, 32), (heart, 24), (flag, 48), (gem, 40)):
    a = strip(f, cell)
    (was, small), (now, same) = snap(OLD, a), snap(NEW, a)
    big = [snap(NEW, a.resize((a.width * s, a.height * s), Image.NEAREST))[0]["native"] for s in (3, 4)]
    bad += (same.tobytes() != a.tobytes()) + sum(n != list(a.size) for n in big)
    print(f"{f.__name__:6} {list(a.size)}: before {was['native']}, now {now['native']} {now['pitch_source']}, enlarged {big}")
    for i, pic in enumerate((a, small, same)):
        pic = pic.resize((a.width * 2, a.height * 2), Image.NEAREST)
        page.paste(pic, (8 + i * (6 * 48 * 2 + 8), y), pic)
    y += 2 * cell + 8
page.save(OUT / "snap-sheets.png")
print("wrong:", bad)
sys.exit(bad > 0)
