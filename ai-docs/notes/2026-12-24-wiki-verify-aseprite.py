"""Prints every output shown on the wiki's Aseprite page.

Run: python 2026-12-24-wiki-verify-aseprite.py <extracted release> <new scratch folder>
The release is `git archive vX.Y.Z | tar -x`, never a working tree. Fixtures are drawn here in code.
Sections are '## label' lines, as wikiwright's outputs and diffout read them.
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image

pxw = Path(sys.argv[1]).resolve() / "skills/pixelwright/scripts/pxw.py"
work = Path(sys.argv[2])
work.mkdir(parents=True)
os.chdir(work)

for i in range(4):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(4 + i % 2, 14):
        for x in range(4, 12):
            im.putpixel((x, y), (58, 123, 213, 255) if x < 9 else (29, 43, 83, 255))
    im.save(f"walk{i}.png")
strip = Image.new("RGBA", (64, 16))
for i in range(4):
    strip.paste(Image.open(f"walk{i}.png"), (16 * i, 0))
strip.save("walk-strip.png")
hand = Image.open("walk0.png")
hand.putpixel((4, 4), (0, 0, 0, 0))
hand.putpixel((6, 7), (255, 236, 39, 255))
hand.save("edited.png")
man = Image.new("RGBA", (20, 16))
man.paste((40, 90, 200, 255), (4, 2, 14, 14))
man.paste((20, 40, 110, 255), (4, 8, 14, 14))
man.paste((220, 170, 120, 255), (8, 6, 18, 10))
man.save("knight.png")
glow = Image.new("RGBA", (16, 16))
glow.putpixel((6, 7), (255, 236, 39, 255))
glow.save("glow.png")

CASES = [
    ("export frames", "aseprite walk.aseprite walk0.png walk1.png walk2.png walk3.png --duration 100,80,100,80 --tag walk:0-3"),
    ("export strip", "aseprite strip.aseprite walk-strip.png --sheet 16 --duration 100 --tag idle:0-1:pingpong --tag walk:2-3"),
    ("summarise", "aseprite strip.aseprite"),
    ("bad sheet width", "aseprite bad.aseprite walk-strip.png --sheet 15"),
    ("mixed sizes", "aseprite bad.aseprite walk0.png walk-strip.png"),
    ("layers", "layers knight.png parts --part arm=8,6,18,10"),
    ("add a layer", "aseprite lit.aseprite walk0.png walk1.png walk2.png walk3.png --name body --layer glow=glow.png"),
    ("touchup", "touchup walk0.png edited.png --diff diff.png"),
]
print("## version")
print(subprocess.run([sys.executable, str(pxw), "--version"], capture_output=True, text=True).stdout.strip())
for label, cmd in CASES:
    r = subprocess.run([sys.executable, str(pxw)] + cmd.split(), capture_output=True, text=True)
    print(f"\n## {label}\n$ python pxw.py {cmd}\n{r.stdout.strip()}")
    if r.stderr.strip():
        print(r.stderr.strip())
    print(f"$ echo $?\n{r.returncode}")
